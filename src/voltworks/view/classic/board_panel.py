"""draw_board rendering for the classic editor."""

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
from .theme import BOARD, GRID, HIGHLIGHT, TEXT


class _BoardPanel(_BoardOverlays):
    def _draw_board(self):
        x, y, width, height = self._board_panel
        self._draw_panel(self._board_panel)
        board = self.controller.project.board
        layer = "ОБРАТНЫЙ" if board.active_layer == BACK_LAYER else "ЛИЦЕВОЙ"
        arcade.draw_text(
            f"ПЛАТА 16 × 16    /    СЛОЙ {layer}",
            x + 14,
            y + height - 25,
            TEXT,
            10,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_lbwh_rectangle_filled(*self._grid_rect, BOARD)
        origin_x, origin_y = self._grid_origin
        cell = self._cell_size
        for column in range(board.width + 1):
            color = HIGHLIGHT if column % 4 == 0 else GRID
            arcade.draw_line(
                origin_x + column * cell,
                origin_y,
                origin_x + column * cell,
                origin_y + board.height * cell,
                color,
                1,
            )
        for row in range(board.height + 1):
            color = HIGHLIGHT if row % 4 == 0 else GRID
            arcade.draw_line(
                origin_x,
                origin_y + row * cell,
                origin_x + board.width * cell,
                origin_y + row * cell,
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
            if item.layer != board.active_layer:
                continue
            spec = self.controller.catalog[item.component_id]
            item_width, item_height = board.footprint(item, spec)
            item_x = origin_x + item.x * cell
            item_y = origin_y + item.y * cell
            item_bounds = (
                item_x + 2,
                item_y + 2,
                item_width * cell - 4,
                item_height * cell - 4,
            )
            arcade.draw_lbwh_rectangle_filled(*item_bounds, (238, 241, 232))
            arcade.draw_lbwh_rectangle_outline(*item_bounds, spec.accent, border_width=2)
            lamp_load = next(
                (load for load in self.controller.simulation_result.loads if load.component is item),
                None,
            )
            if item.component_id == "light_bulb" and lamp_load is not None:
                draw_lamp_glow(
                    item_bounds[0] + item_bounds[2] / 2,
                    item_bounds[1] + item_bounds[3] / 2,
                    min(item_bounds[2], item_bounds[3]) * 0.46,
                    lamp_load.power_w / 1.5,
                )
            symbol_limit = 96.0 if item.component_id == "connector" else 40.0
            draw_board_symbol(
                item.component_id,
                item_bounds[0] + item_bounds[2] / 2,
                item_bounds[1] + item_bounds[3] / 2,
                max(
                    6.0,
                    min(symbol_limit, item_bounds[2] - 4, item_bounds[3] - 4),
                ),
                spec.accent,
                switch_on=item.switch_on,
            )
            if item.failed:
                center_x = item_bounds[0] + item_bounds[2] / 2
                center_y = item_bounds[1] + item_bounds[3] / 2
                draw_broken_component(
                    center_x,
                    center_y,
                    max(
                        12.0,
                        min(40.0, item_bounds[2] - 4, item_bounds[3] - 4),
                    ),
                )
                remaining = self.controller.component_failure_time_remaining(item)
                if remaining is not None:
                    draw_break_countdown(
                        center_x,
                        center_y,
                        max(item_bounds[2], item_bounds[3]) * 0.62,
                        remaining,
                    )
            if item is self.controller.selected_item:
                arcade.draw_lbwh_rectangle_outline(
                    item_x,
                    item_y,
                    item_width * cell,
                    item_height * cell,
                    TEXT,
                    border_width=1,
                )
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

    def _draw_power_strip(self):
        panel_x, panel_y, panel_width, _panel_height = self._board_panel
        width = min(380.0, panel_width - 24)
        height = 104.0
        bounds = (
            panel_x + (panel_width - width) / 2,
            panel_y + 6,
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
                dark_theme=False,
            )
        controls = draw_power_strip(
            bounds,
            self.controller.project.power_strip,
            self.controller.simulation_result,
            dark_theme=False,
        )
        self._buttons.update(controls)
