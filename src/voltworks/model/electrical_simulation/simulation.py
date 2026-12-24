"""Evaluate powered components and the board-level DC operating point."""

from voltworks.model.board import VALID_LAYERS, Board, PlacedComponent
from voltworks.model.components import COMPONENT_PROFILES, OPEN_CIRCUIT_RESISTANCE_OHM, component_resistance_ohm
from voltworks.model.electrical_simulation.network import TracePoint, _build_electrical_nets, _solve_resistive_network
from voltworks.model.electrical_simulation.results import ComponentLoad, SimulationResult
from voltworks.model.electrical_simulation.sources import (
    MAX_INPUT_VOLTAGE_RMS,
    MAX_OUTPUT_POWER_W,
    SUPPLY_EFFICIENCY,
    ACSource,
)


def simulate_board(
    board,
    catalog,
    power_strip,
    source=None,
):
    """Evaluate configured two-terminal loads connected across the DC supply."""
    mains = source if source is not None else ACSource()
    supply = next(
        (item for item in board.components if item.component_id == "connector"),
        None,
    )
    lamp_on = power_strip.switch_on
    if supply is None:
        return SimulationResult(
            None,
            False,
            None,
            None,
            0.0,
            power_strip.pilot_lamp_power_w if lamp_on else 0.0,
            power_strip.pilot_lamp_power_w if lamp_on else 0.0,
            lamp_on,
            "Установите на плату блок питания.",
        )
    if supply.failed:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            power_strip.pilot_lamp_power_w if lamp_on else 0.0,
            power_strip.pilot_lamp_power_w if lamp_on else 0.0,
            lamp_on,
            "Блок питания неисправен — замените его.",
        )
    if not power_strip.switch_on:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            0.0,
            0.0,
            False,
            "Удлинитель выключен.",
        )
    if power_strip.socket_index is None:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            power_strip.pilot_lamp_power_w,
            power_strip.pilot_lamp_power_w,
            True,
            "Вставьте вилку блока питания в одно из трёх отверстий.",
        )
    if mains.rms_voltage > MAX_INPUT_VOLTAGE_RMS:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            0.0,
            0.0,
            lamp_on,
            "Входное напряжение выше предела блока питания.",
            failed_supply=supply,
        )

    spec = catalog.get(supply.component_id)
    if spec is None or len(spec.pads) < 2:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            power_strip.pilot_lamp_power_w,
            power_strip.pilot_lamp_power_w,
            lamp_on,
            "У блока питания не заданы две DC-клеммы.",
        )

    find, nodes_by_pin, grid_node_roots = _build_electrical_nets(board, catalog)
    supply_index = board.components.index(supply)
    supply_pads = sorted(spec.pads, key=lambda pad: pad.index)
    positive_net = find(nodes_by_pin[(supply_index, supply_pads[0].index)])
    negative_net = find(nodes_by_pin[(supply_index, supply_pads[1].index)])
    if positive_net == negative_net:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            0.0,
            power_strip.pilot_lamp_power_w,
            power_strip.pilot_lamp_power_w,
            lamp_on,
            "Короткое замыкание на выходе блока питания.",
            failed_supply=supply,
        )

    voltage = supply.supply_output_voltage_v
    branches = []
    for component_index, item in enumerate(board.components):
        if item is supply or item.failed:
            continue
        component_spec = catalog.get(item.component_id)
        if component_spec is None or len(component_spec.pads) != 2:
            continue
        profile = COMPONENT_PROFILES.get(item.component_id)
        if profile is None:
            raise ValueError(f"Нет электрических параметров для {item.component_id!r}.")
        if item.component_id == "switch":
            continue
        resistance = component_resistance_ohm(item)
        if resistance is None or resistance >= OPEN_CIRCUIT_RESISTANCE_OHM:
            continue
        pads = sorted(component_spec.pads, key=lambda pad: pad.index)
        first_net = find(nodes_by_pin[(component_index, pads[0].index)])
        second_net = find(nodes_by_pin[(component_index, pads[1].index)])
        if first_net == second_net:
            continue
        branches.append((item, profile, first_net, second_net, resistance))

    node_voltages = _solve_resistive_network(
        positive_net,
        negative_net,
        voltage,
        branches,
    )
    candidate_loads: list[ComponentLoad] = []
    energized_components: list[PlacedComponent] = []
    failed_loads: list[PlacedComponent] = []
    total_power = 0.0
    total_current = 0.0
    for item, profile, first_net, second_net, resistance in branches:
        first_voltage = node_voltages.get(first_net)
        second_voltage = node_voltages.get(second_net)
        if first_voltage is None or second_voltage is None:
            continue
        voltage_drop = abs(first_voltage - second_voltage)
        if voltage_drop <= 1e-9:
            continue
        current = voltage_drop / resistance
        actual_power = voltage_drop * current
        total_power += actual_power
        if first_net == positive_net:
            total_current += (first_voltage - second_voltage) / resistance
        elif second_net == positive_net:
            total_current += (second_voltage - first_voltage) / resistance
        energized_components.append(item)
        if (profile.rated_power_w is not None and actual_power > profile.rated_power_w) or (
            profile.max_current_a is not None and current > profile.max_current_a
        ):
            failed_loads.append(item)
            continue
        candidate_loads.append(
            ComponentLoad(
                component=item,
                power_w=actual_power,
                current_a=current,
                heat_loss_w=actual_power,
                voltage_v=voltage_drop,
            )
        )

    if total_power > MAX_OUTPUT_POWER_W:
        return SimulationResult(
            supply,
            False,
            None,
            None,
            total_power,
            power_strip.pilot_lamp_power_w,
            power_strip.pilot_lamp_power_w,
            lamp_on,
            "Перегрузка: блок питания вышел из строя по мощности.",
            failed_loads=tuple(failed_loads),
            failed_supply=supply,
        )

    total_current = abs(total_current)
    supply_input_power = total_power / SUPPLY_EFFICIENCY
    supply_heat_loss = supply_input_power - total_power
    heat_loss = sum(load.heat_loss_w for load in candidate_loads) + supply_heat_loss + power_strip.pilot_lamp_power_w
    active_loads = tuple(candidate_loads)
    status = "DC-питание работает." if total_current > 0 else "Ток в цепи отсутствует."
    trace_currents: dict[TracePoint, float] = {}
    trace_voltages: dict[TracePoint, float] = {}
    for point, node in grid_node_roots.items():
        root = find(node)
        if root in node_voltages:
            trace_currents[point] = total_current
            trace_voltages[point] = node_voltages[root]
    for component_index, item in enumerate(board.components):
        spec = catalog.get(item.component_id)
        if spec is None:
            continue
        for pad in spec.pads:
            root = find(nodes_by_pin[(component_index, pad.index)])
            if root not in node_voltages:
                continue
            x, y = Board.pad_position(item, pad, spec)
            for layer in VALID_LAYERS:
                point = (layer, x, y)
                trace_currents.setdefault(point, total_current)
                trace_voltages.setdefault(point, node_voltages[root])

    return SimulationResult(
        supply,
        True,
        voltage,
        total_current,
        total_power,
        supply_input_power + power_strip.pilot_lamp_power_w,
        heat_loss,
        lamp_on,
        status,
        loads=active_loads,
        failed_loads=tuple(failed_loads),
        trace_currents=trace_currents,
        trace_voltages=trace_voltages,
        energized_components=tuple(energized_components),
    )
