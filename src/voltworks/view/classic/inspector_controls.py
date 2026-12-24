"""Electrical property controls for the inspector panel."""

from __future__ import annotations

import arcade

from voltworks.model.electrical import COMPONENT_PROFILES, format_resistance_ohm
from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.text_layout import wrap_text

from .theme import MUTED, TEXT


class _ElectricalControls:
    def _draw_selected_electrical_controls(
        self,
        item,
        x,
        y,
        width,
    ):
        arcade.draw_text(
            "ПАРАМЕТРЫ МОДЕЛИ · ФИКСИРОВАНЫ",
            x + 12,
            y + 312,
            MUTED,
            7,
            font_name=UI_FONT_NAME,
        )
        if item.component_id == "connector":
            arcade.draw_text(
                "ВХОД AC 220 В / 50 Гц · МАКС. 220 В",
                x + 12,
                y + 312,
                MUTED,
                7,
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                "ВЫХОД DC",
                x + 12,
                y + 285,
                MUTED,
                8,
                bold=True,
                font_name=UI_FONT_NAME,
            )
            self._draw_button(
                "supply-voltage-down",
                "−",
                (x + 10, y + 248, 28, 24),
            )
            self._draw_button(
                "supply-voltage-up",
                "+",
                (x + width - 38, y + 248, 28, 24),
            )
            arcade.draw_text(
                f"{item.supply_output_voltage_v:g} В",
                x + width / 2,
                y + 260,
                TEXT,
                9,
                anchor_x="center",
                anchor_y="center",
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                f"Предел 24 Вт · {24 / item.supply_output_voltage_v:.2f} А",
                x + 12,
                y + 226,
                TEXT,
                8,
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                "КПД 85%; потери преобразования идут в тепло.",
                x + 12,
                y + 207,
                MUTED,
                7,
                width=width - 24,
                multiline=True,
                font_name=UI_FONT_NAME,
            )
            return

        profile = COMPONENT_PROFILES[item.component_id]
        if item.component_id == "resistor":
            self._draw_button(
                "resistance-down",
                "−",
                (x + 10, y + 274, 28, 24),
            )
            self._draw_button(
                "resistance-up",
                "+",
                (x + width - 38, y + 274, 28, 24),
            )
            arcade.draw_text(
                format_resistance_ohm(item.resistance_ohm or profile.resistance_ohm),
                x + width / 2,
                y + 286,
                TEXT,
                9,
                anchor_x="center",
                anchor_y="center",
                font_name=UI_FONT_NAME,
            )
            detail_y = y + 238
        else:
            arcade.draw_text(
                f"СОПРОТИВЛЕНИЕ  {format_resistance_ohm(profile.resistance_ohm)}",
                x + 12,
                y + 281,
                TEXT,
                8,
                font_name=UI_FONT_NAME,
            )
            detail_y = y + 249

        description = wrap_text(profile.description, width - 24, 8, 5)
        arcade.draw_text(
            description,
            x + 12,
            detail_y,
            MUTED,
            8,
            width=width - 24,
            multiline=True,
            font_name=UI_FONT_NAME,
        )
