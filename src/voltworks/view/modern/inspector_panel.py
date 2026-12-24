"""InspectorPanel rendering for the modern editor."""

from __future__ import annotations

import arcade

from voltworks.model.board import BACK_LAYER
from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.text_layout import draw_fitted_text, wrap_text

from .inspector_controls import _ElectricalControls
from .inspector_details import _InspectorDetails
from .theme import ACCENT, MUTED, TEXT


class _InspectorPanel(_ElectricalControls, _InspectorDetails):
    def _draw_inspector(self):
        x, y, width, height = self._right_panel
        self._draw_panel(self._right_panel)
        arcade.draw_text(
            "СВОЙСТВА",
            x + 16,
            y + height - 30,
            TEXT,
            12,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_text(
            "Текущий выбор",
            x + 16,
            y + height - 52,
            MUTED,
            9,
            font_name=UI_FONT_NAME,
        )

        selected_item = self.controller.selected_item
        selected_id = selected_item.component_id if selected_item is not None else self.controller.selected_component_id
        if self.controller.measurement_tool_selected is not None:
            tool_id = self.controller.measurement_tool_selected
            is_clamp = tool_id == self.controller.CURRENT_CLAMP_TOOL_ID
            icon_id = "current_clamp" if is_clamp else "multimeter"
            title = "Токовые клещи" if is_clamp else "Мультиметр"
            title_y = y + height - 94
            draw_catalog_icon(icon_id, x + 23, title_y + 3, 22)
            arcade.draw_text(
                title,
                x + 42,
                title_y - 2,
                TEXT,
                10,
                bold=True,
                font_name=UI_FONT_NAME,
            )
            current = self.controller.measurement_current_a()
            if is_clamp:
                draw_fitted_text(
                    "Щупы мультиметра лежат на столе",
                    x + 16,
                    title_y - 35,
                    MUTED,
                    8,
                    width - 32,
                )
                reading = "— A" if current is None else f"{current:.3f} A"
                self._draw_detail(
                    "ТОК",
                    reading,
                    x + 16,
                    title_y - 83,
                )
                status_y = title_y - 131
            else:
                self._draw_detail(
                    "РЕЖИМ",
                    self.controller.multimeter.mode.value,
                    x + 16,
                    title_y - 35,
                )
                self._draw_detail(
                    "ПОКАЗАНИЕ",
                    self.controller.multimeter_reading(),
                    x + 16,
                    title_y - 83,
                )
                instruction = wrap_text(
                    "Нажмите на валик для выбора режима; перетаскивайте концы щупов на плату или клеммы удлинителя.",
                    width - 32,
                    8,
                    3,
                )
                arcade.draw_text(
                    instruction,
                    x + 16,
                    title_y - 131,
                    MUTED,
                    8,
                    width - 32,
                    multiline=True,
                    font_name=UI_FONT_NAME,
                )
                status_y = title_y - 184
            draw_fitted_text(
                self.controller.simulation_result.status,
                x + 16,
                status_y,
                MUTED,
                8,
                width - 32,
            )
            if is_clamp and self.controller.measurement_position is not None:
                point = self.controller.measurement_position
                self._draw_detail(
                    "НА ПРОВОДЕ",
                    f"X {point[0] + 1}  /  Y {point[1] + 1}",
                    x + 16,
                    status_y - 44,
                )
            return
        if self.controller.trace_tool_selected:
            title_y = y + height - 94
            draw_catalog_icon("copper_circuit", x + 23, title_y + 3, 20)
            arcade.draw_text(
                "Дорожка",
                x + 38,
                title_y - 2,
                TEXT,
                11,
                bold=True,
                font_name=UI_FONT_NAME,
            )
            arcade.draw_text(
                "ИНСТРУМЕНТ",
                x + 16,
                title_y - 25,
                ACCENT,
                8,
                font_name=UI_FONT_NAME,
            )
            instruction = (
                "Зажмите ЛКМ на свободной клетке или контакте. Отпускание "
                "фиксирует дорожку; продолжить можно с любой её точки."
            )
            arcade.draw_text(
                instruction,
                x + 16,
                title_y - 49,
                MUTED,
                9,
                width=width - 32,
                multiline=True,
                font_name=UI_FONT_NAME,
            )
            if self.controller.pending_trace_points is not None:
                start = self.controller.pending_trace_points[0]
                self._draw_detail(
                    "НАЧАЛО",
                    f"X {start[0] + 1}  /  Y {start[1] + 1}",
                    x + 16,
                    title_y - 104,
                )
            return
        if selected_id is None:
            arcade.draw_text(
                "Ничего не выбрано",
                x + 16,
                y + height - 88,
                MUTED,
                10,
                font_name=UI_FONT_NAME,
            )
            return

        spec = self.controller.catalog[selected_id]
        title_y = y + height - 94
        draw_catalog_icon(selected_id, x + 23, title_y + 3, 20)
        draw_fitted_text(
            spec.name,
            x + 38,
            title_y - 2,
            TEXT,
            11,
            width - 54,
            bold=True,
        )
        draw_fitted_text(
            spec.category.upper(),
            x + 16,
            title_y - 25,
            spec.accent,
            8,
            width - 32,
        )
        description = wrap_text(
            spec.description or "Описание отсутствует в предоставленных ресурсах.",
            width - 32,
            9,
            4,
        )
        arcade.draw_text(
            description,
            x + 16,
            title_y - 49,
            MUTED,
            9,
            width=width - 32,
            multiline=True,
            font_name=UI_FONT_NAME,
        )

        details_y = title_y - 106
        self._draw_detail(
            "ГАБАРИТ",
            f"{spec.width} × {spec.height} яч.",
            x + 16,
            details_y,
        )
        if selected_item is not None:
            self._draw_detail(
                "ПОЗИЦИЯ",
                f"X {selected_item.x + 1}  /  Y {selected_item.y + 1}",
                x + 16,
                details_y - 48,
            )
            layer = "обратный" if selected_item.layer == BACK_LAYER else "лицевой"
            self._draw_detail(
                "СЛОЙ",
                layer,
                x + 16,
                details_y - 96,
            )
            self._draw_selected_electrical_controls(selected_item, x, y, width)
            if selected_item.failed:
                self._draw_button(
                    "replace-component",
                    "ЗАМЕНИТЬ",
                    x + 14,
                    y + 144,
                    width - 28,
                    32,
                    danger=True,
                )
            self._draw_button(
                "rotate",
                "ПОВЕРНУТЬ  R",
                x + 14,
                y + 102,
                width - 28,
                32,
                icon_name="circuit_arrows",
            )
            self._draw_button(
                "delete",
                "УДАЛИТЬ  DEL",
                x + 14,
                y + 60,
                width - 28,
                32,
                danger=True,
            )
        else:
            self._draw_detail(
                "СЛОЙ",
                "лицевой" if self.controller.project.board.active_layer == 0 else "обратный",
                x + 16,
                details_y - 48,
            )
            self._draw_button(
                "rotate",
                f"ПОВОРОТ  {self.controller.rotation}°",
                x + 14,
                y + 60,
                width - 28,
                32,
                icon_name="circuit_arrows",
            )

        arcade.draw_text(
            f"НА ПЛАТЕ  {len(self.controller.project.board.components)}",
            x + 16,
            y + 24,
            MUTED,
            9,
            font_name=UI_FONT_NAME,
        )
