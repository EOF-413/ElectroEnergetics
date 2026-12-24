"""Board overlays for traces, placement, and measurements."""

from __future__ import annotations

import arcade

from voltworks.model.board import Board, PlacedComponent, Trace
from voltworks.model.electrical import current_path_between_probes
from voltworks.model.instruments import BoardProbe, MultimeterMode
from voltworks.view.board_symbols import draw_board_symbol
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.multimeter_widget import lead_flow_directions
from voltworks.view.pad_renderer import draw_contact_pad
from voltworks.view.trace_renderer import (
    draw_board_traces,
    draw_current_bubbles,
    draw_probe_current_path,
)

from .theme import DANGER, SUCCESS


class _BoardOverlays:
    def _draw_trace_preview(self):
        points = self.controller.pending_trace_points
        if points is None:
            return
        board = self.controller.project.board
        draw_board_traces(
            [Trace(layer=board.active_layer, points=points)],
            board.active_layer,
            self._grid_origin,
            self._cell_size,
        )

    def _draw_current_flow(self):
        self._multimeter_flow_directions = (0, 0)
        position = self.controller.measurement_position
        board = self.controller.project.board
        if (
            self.controller.measurement_tool_selected == self.controller.CURRENT_CLAMP_TOOL_ID
            and position is not None
            and (self.controller.measurement_current_a() or 0.0) > 0
        ):
            supply = self.controller.simulation_result.supply
            supply_spec = self.controller.catalog.get(supply.component_id) if supply is not None else None
            if supply is not None and supply_spec is not None and len(supply_spec.pads) >= 2:
                supply_pads = sorted(supply_spec.pads, key=lambda pad: pad.index)
                positive = BoardProbe(
                    board.active_layer,
                    *board.pad_position(supply, supply_pads[0], supply_spec),
                )
                negative = BoardProbe(
                    board.active_layer,
                    *board.pad_position(supply, supply_pads[1], supply_spec),
                )
                path = current_path_between_probes(
                    board,
                    self.controller.catalog,
                    positive,
                    negative,
                    tuple(load.component for load in self.controller.simulation_result.loads),
                )
                if path:
                    draw_current_bubbles(
                        path,
                        self._grid_origin,
                        self._cell_size,
                        self._flow_time,
                        position,
                    )

        meter = self.controller.multimeter
        red = meter.red_probe
        black = meter.black_probe
        if (
            meter.mode is not MultimeterMode.DC_VOLTAGE
            or meter.failed
            or not isinstance(red, BoardProbe)
            or not isinstance(black, BoardProbe)
            or red.layer != board.active_layer
            or black.layer != board.active_layer
        ):
            return
        red_voltage = self.controller.simulation_result.voltage_at(
            red.layer,
            red.x,
            red.y,
        )
        black_voltage = self.controller.simulation_result.voltage_at(
            black.layer,
            black.x,
            black.y,
        )
        if red_voltage is None or black_voltage is None:
            return
        self._multimeter_flow_directions = lead_flow_directions(
            red_voltage,
            black_voltage,
        )
        if self._multimeter_flow_directions == (0, 0):
            return
        start, end = (red, black) if self._multimeter_flow_directions[0] < 0 else (black, red)
        path = current_path_between_probes(
            board,
            self.controller.catalog,
            start,
            end,
            tuple(load.component for load in self.controller.simulation_result.loads),
        )
        draw_probe_current_path(
            path,
            self._grid_origin,
            self._cell_size,
            self._flow_time,
        )

    def _draw_move_preview(self):
        item = self.controller.selected_item
        target = self._move_target
        if item is None or target is None:
            return
        spec = self.controller.catalog[item.component_id]
        width, height = self.controller.project.board.footprint(item, spec)
        color = SUCCESS if self.controller.can_move_selected_to(*target) else DANGER
        arcade.draw_lbwh_rectangle_outline(
            self._grid_origin[0] + target[0] * self._cell_size,
            self._grid_origin[1] + target[1] * self._cell_size,
            width * self._cell_size,
            height * self._cell_size,
            color,
            border_width=2,
        )

    def _draw_placement_preview(self):
        cell = self._hover_cell
        component_id = self.controller.selected_component_id
        if (
            cell is None
            or component_id is None
            or self.controller.selected_item is not None
            or self.controller.trace_tool_selected
        ):
            return
        spec = self.controller.catalog[component_id]
        preview = PlacedComponent(
            component_id=component_id,
            x=cell[0],
            y=cell[1],
            rotation=self.controller.rotation,
            layer=self.controller.project.board.active_layer,
        )
        width, height = self.controller.project.board.footprint(preview, spec)
        color = SUCCESS if self.controller.project.board.can_place(preview, self.controller.catalog) else DANGER
        arcade.draw_lbwh_rectangle_outline(
            self._grid_origin[0] + cell[0] * self._cell_size,
            self._grid_origin[1] + cell[1] * self._cell_size,
            width * self._cell_size,
            height * self._cell_size,
            color,
            border_width=2,
        )
        center_x = self._grid_origin[0] + (cell[0] + width / 2) * self._cell_size
        center_y = self._grid_origin[1] + (cell[1] + height / 2) * self._cell_size
        symbol_limit = 96.0 if component_id == "connector" else 52.0
        draw_board_symbol(
            component_id,
            center_x,
            center_y,
            max(
                6.0,
                min(
                    symbol_limit,
                    width * self._cell_size - 8,
                    height * self._cell_size - 8,
                ),
            ),
            color,
        )
        for pad in spec.pads:
            pad_x, pad_y = Board.pad_position(preview, pad, spec)
            draw_contact_pad(
                self._grid_origin[0] + (pad_x + 0.5) * self._cell_size,
                self._grid_origin[1] + (pad_y + 0.5) * self._cell_size,
                self._cell_size,
            )

    def _draw_measurement_probe(self):
        tool_id = self.controller.measurement_tool_selected
        position = self.controller.measurement_position
        if tool_id is None or position is None:
            return
        icon_id = "multimeter" if tool_id == self.controller.MULTIMETER_TOOL_ID else "current_clamp"
        center = (
            self._grid_origin[0] + (position[0] + 0.5) * self._cell_size,
            self._grid_origin[1] + (position[1] + 0.5) * self._cell_size,
        )
        arcade.draw_circle_filled(*center, self._cell_size * 0.47, (18, 31, 32))
        draw_catalog_icon(icon_id, *center, min(24.0, self._cell_size * 1.2))
