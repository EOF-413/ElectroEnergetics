"""Workbench tool rendering for both editor views."""

from __future__ import annotations

import math

import arcade

from voltworks.view.condition_renderer import draw_broken_multimeter
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.multimeter_widget import (
    draw_multimeter,
)
from voltworks.view.text_layout import draw_fitted_text


class _MultimeterDrawing:
    def _draw_desk_tools(self):
        object_bounds = self._desk_object_bounds()
        trace_selected = self.controller.trace_tool_selected
        clamp_selected = self.controller.measurement_tool_selected == self.controller.CURRENT_CLAMP_TOOL_ID
        if self._trace_dragging:
            self._draw_wire_in_hand(self._trace_cursor)
        else:
            self._draw_wire_spool(object_bounds["trace"], trace_selected)
        if self._current_clamp_dragging:
            self._draw_clamp_in_hand(self._current_clamp_cursor)
        elif self.controller.measurement_position is None:
            self._draw_clamp_on_desk(object_bounds["current_clamp"], clamp_selected)

        layout = self._multimeter_layout()
        red_tip, black_tip = self._multimeter_probe_tips(layout)
        draw_multimeter(
            layout,
            self.controller.multimeter.mode,
            self.controller.multimeter_reading(),
            red_tip,
            black_tip,
            flow_time=self._flow_time,
            selector_angle_degrees=self._multimeter_selector_angle,
            selected=(self.controller.measurement_tool_selected == self.controller.MULTIMETER_TOOL_ID),
            dragging_color=self._multimeter_probe_dragging,
            drag_cursor=self._multimeter_drag_cursor,
            lead_flow_directions=self._multimeter_flow_directions,
        )
        remaining = self.controller.multimeter_failure_time_remaining()
        if remaining is not None:
            draw_broken_multimeter(layout.bounds, remaining)
        self._draw_quick_key_badge(
            self.controller.MULTIMETER_TOOL_ID,
            layout.bounds,
        )

    def _draw_wire_spool(self, bounds, selected):
        scale = self._ui_scale
        center_x = bounds[0] + bounds[2] / 2
        center_y = bounds[1] + bounds[3] * 0.62
        self._draw_wire_spool_icon(center_x, center_y, 20 * scale, selected)
        draw_fitted_text(
            "ПРОВОД",
            center_x,
            bounds[1] + 2 * scale,
            (236, 191, 129) if selected else (157, 177, 176),
            8 * scale,
            bounds[2],
            anchor_x="center",
        )
        self._draw_quick_key_badge(self.controller.TRACE_TOOL_ID, bounds)

    def _draw_wire_spool_icon(
        self,
        center_x,
        center_y,
        radius,
        selected,
    ):
        scale = radius / 20
        color = (238, 164, 73) if selected else (128, 146, 143)
        arcade.draw_circle_filled(
            center_x + 2 * scale,
            center_y - 4 * scale,
            radius + scale,
            (19, 25, 27),
        )
        arcade.draw_circle_outline(
            center_x,
            center_y,
            radius,
            color,
            border_width=2,
        )
        for inner_radius in (15, 10, 5):
            arcade.draw_circle_outline(
                center_x,
                center_y,
                inner_radius * scale,
                (219, 154, 86),
                border_width=max(1, 2 * scale),
            )
        arcade.draw_line(
            center_x + 17 * scale,
            center_y - 9 * scale,
            center_x + 25 * scale,
            center_y - 19 * scale,
            (219, 154, 86),
            max(1, 3 * scale),
        )
        arcade.draw_line(
            center_x + 25 * scale,
            center_y - 19 * scale,
            center_x + 32 * scale,
            center_y - 17 * scale,
            (219, 154, 86),
            max(1, 3 * scale),
        )

    def _draw_wire_in_hand(self, cursor):
        if cursor is None:
            return
        scale = self._ui_scale
        points = self.controller.pending_trace_points
        direction = (1.0, 0.0)
        if points:
            last_x, last_y = points[-1]
            start = (
                self._grid_origin[0] + (last_x + 0.5) * self._cell_size,
                self._grid_origin[1] + (last_y + 0.5) * self._cell_size,
            )
            delta_x = cursor[0] - start[0]
            delta_y = cursor[1] - start[1]
            length = math.hypot(delta_x, delta_y)
            if length:
                direction = (delta_x / length, delta_y / length)
            arcade.draw_line(
                *start,
                *cursor,
                (27, 34, 36),
                max(4, self._cell_size * 0.18),
            )
            arcade.draw_line(
                *start,
                *cursor,
                (225, 156, 74),
                max(2, self._cell_size * 0.08),
            )

        unit_x, unit_y = direction
        shaft_start = (
            cursor[0] - unit_x * 9 * scale,
            cursor[1] - unit_y * 9 * scale,
        )
        metal_start = (
            cursor[0] + unit_x * 3 * scale,
            cursor[1] + unit_y * 3 * scale,
        )
        metal_end = (
            cursor[0] + unit_x * 10 * scale,
            cursor[1] + unit_y * 10 * scale,
        )
        arcade.draw_line(
            *shaft_start,
            *metal_end,
            (27, 34, 36),
            max(5, 7 * scale),
        )
        arcade.draw_line(
            *shaft_start,
            *metal_start,
            (225, 156, 74),
            max(3, 4 * scale),
        )
        arcade.draw_line(
            *metal_start,
            *metal_end,
            (220, 226, 221),
            max(1, 2 * scale),
        )
        arcade.draw_circle_filled(
            cursor[0],
            cursor[1],
            3.5 * scale,
            (250, 202, 126),
        )

    def _draw_clamp_on_desk(self, bounds, selected):
        scale = self._ui_scale
        center = (bounds[0] + bounds[2] / 2, bounds[1] + bounds[3] * 0.62)
        arcade.draw_circle_filled(
            center[0] + 2 * scale,
            center[1] - 4 * scale,
            22 * scale,
            (19, 25, 27),
        )
        arcade.draw_circle_outline(
            *center,
            21 * scale,
            (238, 164, 73) if selected else (128, 146, 143),
            border_width=max(1, 2 * scale),
        )
        draw_catalog_icon("current_clamp", *center, 34 * scale)
        draw_fitted_text(
            "КЛЕЩИ",
            center[0],
            bounds[1] + 2 * scale,
            (236, 191, 129) if selected else (157, 177, 176),
            8 * scale,
            bounds[2],
            anchor_x="center",
        )
        self._draw_quick_key_badge(
            self.controller.CURRENT_CLAMP_TOOL_ID,
            bounds,
        )

    def _draw_clamp_in_hand(self, cursor):
        if cursor is None:
            return
        scale = self._ui_scale
        arcade.draw_circle_filled(
            cursor[0] + 3 * scale,
            cursor[1] - 5 * scale,
            21 * scale,
            (19, 25, 27),
        )
        draw_catalog_icon("current_clamp", *cursor, 36 * scale)

    def _draw_quick_key_badge(self, item_id, bounds):
        scale = self._ui_scale
        keys = ", ".join(
            str(slot)
            for slot, bound_item_id in sorted(self.controller.quick_access_bindings.items())
            if bound_item_id == item_id
        )
        if not keys:
            return
        badge_width = min(
            bounds[2] - 4 * scale,
            max(18 * scale, (8 + len(keys) * 5) * scale),
        )
        badge = (
            bounds[0] + bounds[2] - badge_width - 2 * scale,
            bounds[1] + bounds[3] - 15 * scale,
            badge_width,
            12 * scale,
        )
        arcade.draw_lbwh_rectangle_filled(*badge, (30, 39, 41))
        arcade.draw_lbwh_rectangle_outline(
            *badge,
            (238, 164, 73),
            border_width=1,
        )
        draw_fitted_text(
            keys,
            badge[0] + 3 * scale,
            badge[1] + 2 * scale,
            (255, 213, 153),
            7 * scale,
            badge[2] - 6 * scale,
            anchor_x="center",
        )
