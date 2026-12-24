"""Status and property-detail rendering shared by the modern inspector."""

from __future__ import annotations

import arcade

from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.status_renderer import draw_status_message
from voltworks.view.text_layout import draw_fitted_text

from .theme import MUTED, PANEL_EDGE, SUCCESS, TEXT


class _InspectorDetails:
    def _draw_status_bar(self):
        arcade.draw_line(
            20,
            42,
            self._logical_width - 20,
            42,
            PANEL_EDGE,
            1,
        )
        arcade.draw_circle_filled(27, 22, 3, SUCCESS)
        draw_status_message(
            self.controller.status_message,
            38,
            17,
            self._logical_width - 460,
            9,
            MUTED,
        )
        arcade.draw_text(
            "CTRL+S СОХРАНИТЬ   ·   CTRL+O ОТКРЫТЬ   ·   TAB СЛОЙ",
            self._logical_width - 380,
            17,
            MUTED,
            8,
            font_name=UI_FONT_NAME,
        )

    def _draw_detail(self, label, value, x, y):
        max_width = self._right_panel[2] - (x - self._right_panel[0]) - 16
        draw_fitted_text(label, x, y, MUTED, 8, max_width)
        draw_fitted_text(value, x, y - 17, TEXT, 10, max_width)
