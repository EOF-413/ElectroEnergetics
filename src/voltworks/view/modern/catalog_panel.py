"""CatalogPanel rendering for the modern editor."""

from __future__ import annotations

import arcade

from voltworks.view.font_style import CATEGORY_FONT_SIZE, UI_FONT_NAME
from voltworks.view.hit_testing import point_in_bounds
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.text_layout import draw_fitted_text

from .theme import ACCENT, MUTED, PANEL, PANEL_EDGE, TEXT


class _CatalogPanel:
    def _draw_component_catalog(self):
        x, y, width, height = self._left_panel
        self._draw_panel(self._left_panel)
        arcade.draw_text(
            "КОМПОНЕНТЫ",
            x + 16,
            y + height - 30,
            TEXT,
            12,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_text(
            "Выберите деталь для размещения",
            x + 16,
            y + height - 49,
            MUTED,
            9,
            font_name=UI_FONT_NAME,
        )

        self._component_rows.clear()
        self._category_buttons.clear()
        self._draw_catalog_categories(x, y, width, height)
        component_ids = self._catalog_sections[self._selected_category]
        row_height = min(
            36.0,
            max(22.0, (height - 242) / 18),
        )
        visible_count = max(1, int((height - 220) // row_height))
        maximum_scroll = max(0, len(component_ids) - visible_count)
        self._component_scroll = min(self._component_scroll, maximum_scroll)
        row_top = y + height - 170

        visible_ids = component_ids[self._component_scroll : self._component_scroll + visible_count]
        for visible_index, component_id in enumerate(visible_ids):
            spec = self.controller.catalog[component_id]
            name = spec.name
            icon_id = component_id
            row = (
                x + 9,
                row_top - (visible_index + 1) * row_height,
                width - 18,
                row_height - 3,
            )
            self._component_rows[component_id] = row
            selected = component_id == self.controller.selected_component_id and self.controller.selected_item is None
            if selected:
                arcade.draw_lbwh_rectangle_filled(*row, (37, 52, 56))
            draw_catalog_icon(
                icon_id,
                row[0] + 14,
                row[1] + row[3] / 2,
                min(22.0, row[3] - 4),
            )
            draw_fitted_text(
                name,
                row[0] + 30,
                row[1] + row[3] / 2 - 6,
                TEXT if selected else MUTED,
                10,
                row[2] - 66,
                bold=selected,
            )
            keys = ", ".join(
                str(slot)
                for slot, bound_id in sorted(self.controller.quick_access_bindings.items())
                if bound_id == component_id
            )
            if keys:
                draw_fitted_text(
                    keys,
                    row[0] + row[2] - 7,
                    row[1] + row[3] / 2 - 5,
                    MUTED,
                    CATEGORY_FONT_SIZE,
                    min(32, row[2] - 42),
                    anchor_x="right",
                )

        draw_fitted_text(
            "Наведи/выбери · 1× выбор · быстро 2× назначить",
            x + 14,
            y + 18,
            MUTED,
            7,
            width - 28,
        )
        draw_fitted_text(
            "ЛКМ: выбор  ·  СКМ: копия/перенос  ·  ПКМ: удалить",
            x + 14,
            y + 7,
            MUTED,
            7,
            width - 28,
        )

    def _draw_catalog_categories(
        self,
        x,
        y,
        width,
        height,
    ):
        arcade.draw_text(
            "РАЗДЕЛЫ",
            x + 14,
            y + height - 68,
            MUTED,
            CATEGORY_FONT_SIZE,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        columns = 2
        gap = 4.0
        button_width = (width - 22 - gap) / columns
        top = y + height - 72
        for index, category in enumerate(self._catalog_sections):
            row_index, column = divmod(index, columns)
            bounds = (
                x + 9 + column * (button_width + gap),
                top - (row_index + 1) * 22,
                button_width,
                19,
            )
            self._category_buttons[category] = bounds
            selected = category == self._selected_category
            arcade.draw_lbwh_rectangle_filled(
                *bounds,
                (37, 52, 56) if selected else PANEL,
            )
            arcade.draw_lbwh_rectangle_outline(
                *bounds,
                ACCENT if selected else PANEL_EDGE,
                border_width=1,
            )
            draw_fitted_text(
                category,
                bounds[0] + bounds[2] / 2,
                bounds[1] + bounds[3] / 2,
                TEXT if selected else MUTED,
                CATEGORY_FONT_SIZE,
                bounds[2] - 8,
                anchor_x="center",
                anchor_y="center",
                bold=selected,
            )

    def _update_catalog_hover(self, x, y):
        self._hovered_catalog_id = self._desk_tool_target_at(x, y) or next(
            (component_id for component_id, bounds in self._component_rows.items() if point_in_bounds(bounds, x, y)),
            None,
        )
