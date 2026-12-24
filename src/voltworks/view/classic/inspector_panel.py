"""InspectorPanel rendering for the classic editor."""

from __future__ import annotations

import arcade

from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.status_renderer import draw_status_message
from voltworks.view.text_layout import draw_fitted_text, wrap_text

from .inspector_controls import _ElectricalControls
from .theme import MUTED, PANEL_EDGE, TEXT


class _InspectorPanel(_ElectricalControls):
    def _draw_properties(self):
        x, y, width, height = self._right_panel
        self._draw_panel(self._right_panel)
        arcade.draw_text(
            "СВОЙСТВА",
            x + 12,
            y + height - 26,
            TEXT,
            10,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        selected_item = self.controller.selected_item
        component_id = (
            selected_item.component_id if selected_item is not None else self.controller.selected_component_id
        )
        if self.controller.measurement_tool_selected is not None:
            tool_id = self.controller.measurement_tool_selected
            is_clamp = tool_id == self.controller.CURRENT_CLAMP_TOOL_ID
            icon_id = "current_clamp" if is_clamp else "multimeter"
            title = "Токовые клещи" if is_clamp else "Мультиметр"
            top = y + height - 52
            draw_catalog_icon(icon_id, x + 20, top + 1, 18)
            arcade.draw_text(title, x + 34, top - 4, TEXT, 9, bold=True, font_name=UI_FONT_NAME)
            current = self.controller.measurement_current_a()
            if is_clamp:
                draw_fitted_text(
                    "Клещи ставятся на дорожку; мультиметр лежит на столе.",
                    x + 12,
                    top - 24,
                    MUTED,
                    8,
                    width - 24,
                )
                reading = "— A" if current is None else f"{current:.3f} A"
                draw_fitted_text(
                    reading,
                    x + 12,
                    top - 52,
                    TEXT,
                    8,
                    width - 24,
                )
                status = wrap_text(
                    self.controller.simulation_result.status,
                    width - 24,
                    8,
                    4,
                )
                arcade.draw_text(
                    status,
                    x + 12,
                    top - 72,
                    MUTED,
                    8,
                    width=width - 24,
                    multiline=True,
                    font_name=UI_FONT_NAME,
                )
            else:
                draw_fitted_text(
                    f"РЕЖИМ  {self.controller.multimeter.mode.value}",
                    x + 12,
                    top - 24,
                    MUTED,
                    8,
                    width - 24,
                )
                draw_fitted_text(
                    self.controller.multimeter_reading(),
                    x + 12,
                    top - 52,
                    TEXT,
                    8,
                    width - 24,
                )
                instruction = wrap_text(
                    "Нажмите на валик и перетащите концы щупов к контактам.",
                    width - 24,
                    8,
                    3,
                )
                arcade.draw_text(
                    instruction,
                    x + 12,
                    top - 72,
                    MUTED,
                    8,
                    width=width - 24,
                    multiline=True,
                    font_name=UI_FONT_NAME,
                )
            return
        if self.controller.trace_tool_selected:
            top = y + height - 52
            draw_catalog_icon("copper_circuit", x + 20, top + 1, 18)
            draw_fitted_text(
                "Дорожка",
                x + 34,
                top - 4,
                TEXT,
                9,
                width - 46,
                bold=True,
            )
            arcade.draw_text(
                "ИНСТРУМЕНТ",
                x + 12,
                top - 24,
                MUTED,
                8,
                font_name=UI_FONT_NAME,
            )
            instruction = wrap_text(
                "Зажмите ЛКМ на свободной клетке или контакте. Отпускание "
                "фиксирует дорожку; продолжить можно с любой её точки.",
                width - 24,
                8,
                4,
            )
            arcade.draw_text(
                instruction,
                x + 12,
                top - 48,
                MUTED,
                8,
                width=width - 24,
                multiline=True,
                font_name=UI_FONT_NAME,
            )
            return
        if component_id is None:
            return

        spec = self.controller.catalog[component_id]
        top = y + height - 52
        draw_catalog_icon(spec.component_id, x + 20, top + 1, 18)
        draw_fitted_text(
            spec.name,
            x + 34,
            top - 4,
            TEXT,
            9,
            width - 48,
            bold=True,
        )
        draw_fitted_text(
            spec.category,
            x + 12,
            top - 24,
            MUTED,
            8,
            width - 24,
        )
        draw_fitted_text(
            f"Footprint: {spec.width} × {spec.height}",
            x + 12,
            top - 51,
            TEXT,
            8,
            width - 24,
        )
        draw_fitted_text(
            f"Контактов: {len(spec.pads)}",
            x + 12,
            top - 70,
            TEXT,
            8,
            width - 24,
        )
        description = spec.description or "Описание отсутствует в предоставленных ресурсах."
        description = wrap_text(description, width - 24, 8, 4)
        arcade.draw_text(
            description,
            x + 12,
            top - 97,
            MUTED,
            8,
            width=width - 24,
            multiline=True,
            font_name=UI_FONT_NAME,
        )
        if selected_item is not None:
            arcade.draw_text(
                f"X {selected_item.x + 1} / Y {selected_item.y + 1}",
                x + 12,
                y + 196,
                TEXT,
                8,
                font_name=UI_FONT_NAME,
            )
            self._draw_selected_electrical_controls(
                selected_item,
                x,
                y,
                width,
            )
            if selected_item.failed:
                self._draw_button(
                    "replace-component",
                    "ЗАМЕНИТЬ  /  ВЫКЛЮЧИТЬ СНАЧАЛА",
                    (x + 10, y + 150, width - 20, 28),
                    danger=True,
                )
            self._draw_button(
                "rotate",
                "ПОВЕРНУТЬ  R",
                (x + 10, y + 112, width - 20, 28),
                icon_name="circuit_arrows",
            )
            self._draw_button(
                "delete",
                "УДАЛИТЬ  DEL",
                (x + 10, y + 76, width - 20, 28),
                danger=True,
            )
        else:
            self._draw_button(
                "rotate",
                f"ПОВОРОТ {self.controller.rotation}°  /  R",
                (x + 10, y + 76, width - 20, 28),
                icon_name="circuit_arrows",
            )
        self._draw_button(
            "layer",
            "СМЕНИТЬ СЛОЙ  /  TAB",
            (x + 10, y + 40, width - 20, 28),
        )

    def _draw_status(self):
        arcade.draw_line(
            14,
            38,
            self._logical_width - 14,
            38,
            PANEL_EDGE,
            1,
        )
        draw_status_message(
            self.controller.status_message,
            18,
            17,
            self._logical_width - 32,
            8,
            MUTED,
        )
