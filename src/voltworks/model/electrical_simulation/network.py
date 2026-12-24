"""Board connectivity graph and resistive network solver."""

from collections import defaultdict, deque
from itertools import pairwise

from voltworks.model.board import VALID_LAYERS, Board

GRID_NODE = 0
PIN_NODE = 1
ElectricalNode = tuple[int, int, int, int]
TracePoint = tuple[int, int, int]


def _solve_resistive_network(
    positive_net,
    negative_net,
    voltage,
    branches,
):
    fixed_voltages = {positive_net: voltage, negative_net: 0.0}
    adjacency: dict[ElectricalNode, set[ElectricalNode]] = defaultdict(set)
    for _item, _profile, first_net, second_net, _resistance in branches:
        if first_net == second_net:
            continue
        adjacency[first_net].add(second_net)
        adjacency[second_net].add(first_net)

    reachable = set(fixed_voltages)
    pending = deque(fixed_voltages)
    while pending:
        node = pending.popleft()
        for neighbor in adjacency[node]:
            if neighbor not in reachable:
                reachable.add(neighbor)
                pending.append(neighbor)

    unknown_nodes = sorted(reachable - fixed_voltages.keys())
    if not unknown_nodes:
        return fixed_voltages

    indices = {node: index for index, node in enumerate(unknown_nodes)}
    matrix = [[0.0] * (len(unknown_nodes) + 1) for _ in unknown_nodes]
    for _item, _profile, first_net, second_net, resistance in branches:
        if first_net == second_net:
            continue
        conductance = 1.0 / resistance
        for node, other in ((first_net, second_net), (second_net, first_net)):
            row = indices.get(node)
            if row is None:
                continue
            matrix[row][row] += conductance
            other_column = indices.get(other)
            if other_column is not None:
                matrix[row][other_column] -= conductance
            else:
                matrix[row][-1] += conductance * fixed_voltages[other]

    for column in range(len(unknown_nodes)):
        pivot = max(
            range(column, len(unknown_nodes)),
            key=lambda row: abs(matrix[row][column]),
        )
        if abs(matrix[pivot][column]) < 1e-18:
            raise ArithmeticError("Не удалось определить напряжение в цепи.")
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        divisor = matrix[column][column]
        for entry in range(column, len(unknown_nodes) + 1):
            matrix[column][entry] /= divisor
        for row in range(len(unknown_nodes)):
            if row == column:
                continue
            factor = matrix[row][column]
            if factor == 0:
                continue
            for entry in range(column, len(unknown_nodes) + 1):
                matrix[row][entry] -= factor * matrix[column][entry]

    node_voltages = dict(fixed_voltages)
    node_voltages.update((node, matrix[index][-1]) for node, index in indices.items())
    return node_voltages


def _build_electrical_nets(
    board,
    catalog,
):
    parents: dict[ElectricalNode, ElectricalNode] = {}

    def find(node):
        parents.setdefault(node, node)
        if parents[node] != node:
            parents[node] = find(parents[node])
        return parents[node]

    def union(first, second):
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            parents[second_root] = first_root

    grid_nodes: dict[TracePoint, ElectricalNode] = {}
    for trace in board.traces:
        points = [(GRID_NODE, trace.layer, x, y) for x, y in trace.points]
        for point, node in zip(trace.points, points):
            grid_nodes[(trace.layer, point[0], point[1])] = node
            find(node)
        for first, second in pairwise(points):
            union(first, second)

    pin_nodes: dict[tuple[int, int], ElectricalNode] = {}
    for component_index, item in enumerate(board.components):
        spec = catalog.get(item.component_id)
        if spec is None:
            continue
        for pad in spec.pads:
            pin_node = (PIN_NODE, component_index, pad.index, 0)
            pin_nodes[(component_index, pad.index)] = pin_node
            find(pin_node)
            x, y = Board.pad_position(item, pad, spec)
            for layer in VALID_LAYERS:
                grid_node = grid_nodes.get((layer, x, y))
                if grid_node is not None:
                    union(pin_node, grid_node)

    for component_index, item in enumerate(board.components):
        if item.component_id != "switch" or not item.switch_on or item.failed:
            continue
        spec = catalog.get(item.component_id)
        if spec is None or len(spec.pads) != 2:
            continue
        pads = sorted(spec.pads, key=lambda pad: pad.index)
        union(
            pin_nodes[(component_index, pads[0].index)],
            pin_nodes[(component_index, pads[1].index)],
        )

    grid_roots = {point: find(node) for point, node in grid_nodes.items()}
    return find, pin_nodes, grid_roots
