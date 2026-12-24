"""CatalogPanel rendering for the classic editor."""

from __future__ import annotations

import arcade

from voltworks.view.font_style import CATEGORY_FONT_SIZE, UI_FONT_NAME
from voltworks.view.hit_testing import point_in_bounds
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.text_layout import draw_fitted_text

from .theme import HIGHLIGHT, MUTED, PANEL, PANEL_EDGE, TEXT


class _CatalogPanel:
    def _draw_catalog_categories(
        self,
        x,
        y,
        width,
        height,
    ):
        arcade.draw_text(
            "РАЗДЕЛЫ",
            x + 12,
            y + height - 62,
            MUTED,
            CATEGORY_FONT_SIZE,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        columns = 2
        gap = 4.0
        button_width = (width - 18 - gap) / columns
        top = y + height - 66
        for index, category in enumerate(self._catalog_sections):
            row_index, column = divmod(index, columns)
            bounds = (
                x + 7 + column * (button_width + gap),
                top - (row_index + 1) * 22,
                button_width,
                19,
            )
            self._category_buttons[category] = bounds
            selected = category == self._selected_category
            arcade.draw_lbwh_rectangle_filled(
                *bounds,
                (222, 232, 228) if selected else PANEL,
            )
            arcade.draw_lbwh_rectangle_outline(
                *bounds,
                HIGHLIGHT if selected else PANEL_EDGE,
                border_width=1,
            )
            arcade.draw_text(
                category,
                bounds[0] + bounds[2] / 2,
                bounds[1] + bounds[3] / 2,
                TEXT if selected else MUTED,
                CATEGORY_FONT_SIZE,
                anchor_x="center",
                anchor_y="center",
                bold=selected,
                font_name=UI_FONT_NAME,
            )

    def _update_catalog_hover(self, x, y):
        self._hovered_catalog_id = self._desk_tool_target_at(x, y) or next(
            (component_id for component_id, bounds in self._rows.items() if point_in_bounds(bounds, x, y)),
            None,
        )

    def _visible_count(self):
        return max(1, int((self._left_panel[3] - 170) // 22.0))

    def _draw_catalog(self):
        x, y, width, height = self._left_panel
        self._draw_panel(self._left_panel)
        arcade.draw_text(
            "КАТАЛОГ КОМПОНЕНТОВ",
            x + 12,
            y + height - 26,
            TEXT,
            10,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_text(
            f"{len(self._catalog_sections[self._selected_category])} элементов",
            x + 12,
            y + height - 44,
            MUTED,
            8,
            font_name=UI_FONT_NAME,
        )

        self._rows.clear()
        self._category_buttons.clear()
        self._draw_catalog_categories(x, y, width, height)
        row_height = 22.0
        visible_count = self._visible_count()
        maximum_scroll = max(
            0,
            len(self._catalog_sections[self._selected_category]) - visible_count,
        )
        self._scroll = min(self._scroll, maximum_scroll)
        catalog_ids = self._catalog_sections[self._selected_category]
        row_top = y + height - 170
        visible_ids = catalog_ids[self._scroll : self._scroll + visible_count]
        for visible_index, component_id in enumerate(visible_ids):
            name = self.controller.catalog[component_id].name
            icon_id = component_id
            row = (
                x + 6,
                row_top - (visible_index + 1) * row_height,
                width - 12,
                row_height - 2,
            )
            self._rows[component_id] = row
            selected = component_id == self.controller.selected_component_id and self.controller.selected_item is None
            if selected:
                arcade.draw_lbwh_rectangle_filled(*row, (222, 232, 228))
            draw_catalog_icon(
                icon_id,
                row[0] + 12,
                row[1] + row[3] / 2,
                min(16.0, row[3] - 2),
            )
            draw_fitted_text(
                name,
                row[0] + 24,
                row[1] + 5,
                TEXT,
                8,
                row[2] - 48,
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
                    row[0] + row[2] - 5,
                    row[1] + 5,
                    MUTED,
                    8,
                    min(34, row[2] - 32),
                    anchor_x="right",
                )

        draw_fitted_text(
            "Наведи/выбери · 1× выбор · быстро 2× назначить",
            x + 12,
            y + 20,
            MUTED,
            7,
            width - 24,
        )
        draw_fitted_text(
            "Колесо мыши: список · ПКМ: удалить",
            x + 12,
            y + 8,
            MUTED,
            7,
            width - 24,
        )
