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
            x + 16,
            y + 316,
            MUTED,
            7,
            font_name=UI_FONT_NAME,
        )
        if item.component_id == "connector":
            arcade.draw_text(
                "ВХОД  AC 220 В / 50 Гц   ·   МАКС. 220 В",
                x + 16,
                y + 316,
                MUTED,
                7,
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                "ВЫХОД  DC",
                x + 16,
                y + 287,
                MUTED,
                8,
                bold=True,
                font_name=UI_FONT_NAME,
            )
            self._draw_button(
                "supply-voltage-down",
                "−",
                x + 14,
                y + 250,
                30,
                26,
            )
            self._draw_button(
                "supply-voltage-up",
                "+",
                x + width - 44,
                y + 250,
                30,
                26,
            )
            arcade.draw_text(
                f"{item.supply_output_voltage_v:g} В",
                x + width / 2,
                y + 263,
                TEXT,
                10,
                anchor_x="center",
                anchor_y="center",
                font_name=UI_FONT_NAME,
            )
            maximum_current = 24.0 / item.supply_output_voltage_v
            arcade.draw_text(
                f"Предел: 24 Вт / {maximum_current:.2f} А",
                x + 16,
                y + 231,
                TEXT,
                8,
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                "КПД 85% · потери блока идут в тепло",
                x + 16,
                y + 211,
                MUTED,
                7,
                font_name=UI_FONT_NAME,
            )
            return

        profile = COMPONENT_PROFILES[item.component_id]
        if item.component_id == "resistor":
            self._draw_button(
                "resistance-down",
                "−",
                x + 14,
                y + 278,
                30,
                24,
            )
            self._draw_button(
                "resistance-up",
                "+",
                x + width - 44,
                y + 278,
                30,
                24,
            )
            resistance = item.resistance_ohm or profile.resistance_ohm
            arcade.draw_text(
                format_resistance_ohm(resistance),
                x + width / 2,
                y + 290,
                TEXT,
                9,
                anchor_x="center",
                anchor_y="center",
                font_name=UI_FONT_NAME,
            )
            detail_y = y + 244
        else:
            arcade.draw_text(
                f"СОПРОТИВЛЕНИЕ  {format_resistance_ohm(profile.resistance_ohm)}",
                x + 16,
                y + 286,
                TEXT,
                8,
                font_name=UI_FONT_NAME,
            )
            detail_y = y + 254

        description = wrap_text(profile.description, width - 32, 8, 5)
        arcade.draw_text(
            description,
            x + 16,
            detail_y,
            MUTED,
            8,
            width - 32,
            multiline=True,
            font_name=UI_FONT_NAME,
        )
