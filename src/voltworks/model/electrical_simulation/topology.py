"""Copper connectivity and visible current-path queries."""

from collections import defaultdict, deque
from itertools import pairwise

from voltworks.model.board import Board
from voltworks.model.electrical_simulation.network import _build_electrical_nets


def are_board_points_connected(
    board,
    catalog,
    first,
    second,
):
    """Return whether two probe contacts share one copper/pad network."""
    find, nodes_by_pin, grid_roots = _build_electrical_nets(board, catalog)

    def root_at(probe):
        trace_root = grid_roots.get((probe.layer, probe.x, probe.y))
        if trace_root is not None:
            return find(trace_root)
        for component_index, item in enumerate(board.components):
            spec = catalog.get(item.component_id)
            if spec is None:
                continue
            for pad in spec.pads:
                if Board.pad_position(item, pad, spec) == (probe.x, probe.y):
                    pin_node = nodes_by_pin.get((component_index, pad.index))
                    if pin_node is not None:
                        return find(pin_node)
        return None

    first_root = root_at(first)
    second_root = root_at(second)
    return first_root is not None and first_root == second_root


def current_path_between_probes(
    board,
    catalog,
    first,
    second,
    active_loads,
):
    """Find a visible-layer route through copper and simulated two-pin loads."""
    if first.layer != second.layer:
        return ()

    adjacency: dict[tuple[int, int], set[tuple[int, int]]] = defaultdict(set)
    for trace in board.traces:
        if trace.layer != first.layer:
            continue
        for start, end in pairwise(trace.points):
            adjacency[start].add(end)
            adjacency[end].add(start)

    for item in active_loads:
        spec = catalog.get(item.component_id)
        if spec is None or len(spec.pads) != 2:
            continue
        pads = sorted(spec.pads, key=lambda pad: pad.index)
        start = Board.pad_position(item, pads[0], spec)
        end = Board.pad_position(item, pads[1], spec)
        adjacency[start].add(end)
        adjacency[end].add(start)

    for item in board.components:
        if item.component_id != "switch" or not item.switch_on or item.failed:
            continue
        spec = catalog.get(item.component_id)
        if spec is None or len(spec.pads) != 2:
            continue
        pads = sorted(spec.pads, key=lambda pad: pad.index)
        start = Board.pad_position(item, pads[0], spec)
        end = Board.pad_position(item, pads[1], spec)
        adjacency[start].add(end)
        adjacency[end].add(start)

    start = (first.x, first.y)
    end = (second.x, second.y)
    if start not in adjacency or end not in adjacency:
        return ()
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    pending = deque([start])
    while pending:
        point = pending.popleft()
        if point == end:
            break
        for neighbor in sorted(adjacency[point]):
            if neighbor not in parent:
                parent[neighbor] = point
                pending.append(neighbor)
    if end not in parent:
        return ()

    path = [end]
    while path[-1] != start:
        previous = parent[path[-1]]
        if previous is None:
            return ()
        path.append(previous)
    return tuple(reversed(path))
