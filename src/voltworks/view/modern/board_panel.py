"""BoardPanel rendering for the modern editor."""

from __future__ import annotations

import arcade

from voltworks.model.board import BACK_LAYER
from voltworks.view.board_symbols import draw_board_symbol
from voltworks.view.condition_renderer import (
    draw_break_countdown,
    draw_broken_component,
)
from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.lamp_renderer import draw_lamp_glow
from voltworks.view.pad_renderer import draw_board_pads
from voltworks.view.power_strip_renderer import draw_power_strip, draw_power_supply_cord
from voltworks.view.trace_renderer import (
    draw_board_traces,
)

from .board_overlays import _BoardOverlays
from .theme import GRID_BACKGROUND, GRID_LINE, GRID_MAJOR, MUTED, TEXT


class _BoardPanel(_BoardOverlays):
    def _draw_component(self, item):
        spec = self.controller.catalog[item.component_id]
        cell = self._cell_size
        width, height = self.controller.project.board.footprint(item, spec)
        x = self._grid_origin[0] + item.x * cell
        y = self._grid_origin[1] + item.y * cell
        bounds = (x + 2, y + 2, width * cell - 4, height * cell - 4)
        arcade.draw_lbwh_rectangle_filled(*bounds, (26, 42, 45))
        arcade.draw_lbwh_rectangle_outline(*bounds, spec.accent, border_width=1.5)
        arcade.draw_lbwh_rectangle_filled(
            bounds[0],
            bounds[1],
            3,
            bounds[3],
            spec.accent,
        )
        lamp_load = next(
            (load for load in self.controller.simulation_result.loads if load.component is item),
            None,
        )
        if item.component_id == "light_bulb" and lamp_load is not None:
            draw_lamp_glow(
                bounds[0] + bounds[2] / 2,
                bounds[1] + bounds[3] / 2,
                min(bounds[2], bounds[3]) * 0.46,
                lamp_load.power_w / 1.5,
            )
        symbol_limit = 96.0 if item.component_id == "connector" else 52.0
        draw_board_symbol(
            item.component_id,
            bounds[0] + bounds[2] / 2,
            bounds[1] + bounds[3] / 2,
            max(6.0, min(symbol_limit, bounds[2] - 8, bounds[3] - 8)),
            spec.accent,
            switch_on=item.switch_on,
        )
        if item.failed:
            center_x = bounds[0] + bounds[2] / 2
            center_y = bounds[1] + bounds[3] / 2
            draw_broken_component(
                center_x,
                center_y,
                max(12.0, min(40.0, bounds[2] - 4, bounds[3] - 4)),
            )
            remaining = self.controller.component_failure_time_remaining(item)
            if remaining is not None:
                draw_break_countdown(
                    center_x,
                    center_y,
                    max(bounds[2], bounds[3]) * 0.62,
                    remaining,
                )
        if item is self.controller.selected_item:
            arcade.draw_lbwh_rectangle_outline(
                x,
                y,
                width * cell,
                height * cell,
                TEXT,
                border_width=1.5,
            )

    def _draw_board(self):
        self._draw_panel(self._board_panel)
        x, y, _width, height = self._board_panel
        board = self.controller.project.board
        layer_name = "ОБРАТНЫЙ" if board.active_layer == BACK_LAYER else "ЛИЦЕВОЙ"
        arcade.draw_text(
            "РАБОЧАЯ ОБЛАСТЬ",
            x + 16,
            y + height - 30,
            TEXT,
            12,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_text(
            f"СЛОЙ {layer_name}   ·   {board.width} × {board.height}",
            x + 16,
            y + height - 49,
            MUTED,
            9,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_lbwh_rectangle_filled(*self._grid_rect, GRID_BACKGROUND)

        origin_x, origin_y = self._grid_origin
        cell = self._cell_size
        for grid_x in range(board.width + 1):
            color = GRID_MAJOR if grid_x % 4 == 0 else GRID_LINE
            arcade.draw_line(
                origin_x + grid_x * cell,
                origin_y,
                origin_x + grid_x * cell,
                origin_y + board.height * cell,
                color,
                1,
            )
        for grid_y in range(board.height + 1):
            color = GRID_MAJOR if grid_y % 4 == 0 else GRID_LINE
            arcade.draw_line(
                origin_x,
                origin_y + grid_y * cell,
                origin_x + board.width * cell,
                origin_y + grid_y * cell,
                color,
                1,
            )

        draw_board_traces(
            board.traces,
            board.active_layer,
            self._grid_origin,
            self._cell_size,
        )
        for item in board.components:
            if item.layer == board.active_layer:
                self._draw_component(item)
        self._draw_trace_preview()
        self._draw_current_flow()
        draw_board_pads(
            board.components,
            self.controller.catalog,
            self._grid_origin,
            self._cell_size,
        )
        self._draw_measurement_probe()
        self._draw_move_preview()
        self._draw_placement_preview()
        self._draw_power_strip()
        arcade.draw_text(
            "TAB  /  СЛОИ",
            x + 16,
            y + 14,
            MUTED,
            8,
            font_name=UI_FONT_NAME,
        )

    def _draw_power_strip(self):
        panel_x, panel_y, panel_width, _panel_height = self._board_panel
        width = min(380.0, panel_width - 24)
        height = 104.0
        bounds = (
            panel_x + (panel_width - width) / 2,
            panel_y + 8,
            width,
            height,
        )
        supply = self.controller.simulation_result.supply
        if supply is not None and self.controller.project.power_strip.socket_index is not None:
            spec = self.controller.catalog[supply.component_id]
            supply_width, supply_height = self.controller.project.board.footprint(
                supply,
                spec,
            )
            start = (
                self._grid_origin[0] + (supply.x + supply_width / 2) * self._cell_size,
                self._grid_origin[1] + (supply.y + supply_height / 2) * self._cell_size,
            )
            draw_power_supply_cord(
                start,
                self._grid_rect,
                bounds,
                self.controller.project.power_strip.socket_index,
                dark_theme=True,
            )
        controls = draw_power_strip(
            bounds,
            self.controller.project.power_strip,
            self.controller.simulation_result,
            dark_theme=True,
        )
        self._buttons.update(controls)
