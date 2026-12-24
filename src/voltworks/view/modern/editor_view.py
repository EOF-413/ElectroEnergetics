"""Arcade presentation and input handling for the circuit board editor."""

from __future__ import annotations

import arcade

from voltworks.view.catalog_sections import ALL_SECTION, build_catalog_sections
from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.icons import draw_icon
from voltworks.view.multimeter_panel import _MultimeterPanel
from voltworks.view.multimeter_widget import selector_angle_for_mode
from voltworks.view.quick_access import QuickAccessKeyHandler
from voltworks.view.scaling import ScaledCoordinateView
from voltworks.view.text_layout import draw_fitted_text

from .board_panel import _BoardPanel
from .catalog_panel import _CatalogPanel
from .inspector_panel import _InspectorPanel
from .interactions import _ModernEditorInteraction
from .theme import (
    BACKGROUND,
    DANGER,
    MUTED,
    PANEL,
    PANEL_EDGE,
    TEXT,
)


class EditorView(
    _ModernEditorInteraction,
    _CatalogPanel,
    _BoardPanel,
    _InspectorPanel,
    _MultimeterPanel,
    ScaledCoordinateView,
    arcade.View,
):
    """Draw the workspace and route user input to the editor controller."""

    def __init__(
        self,
        controller,
        on_save_requested,
        on_open_requested,
        on_new_requested,
    ):
        super().__init__()
        self._initialize_scaled_coordinates(1440, 900)
        self.controller = controller
        self._quick_access_handler = QuickAccessKeyHandler(controller)
        self.on_save_requested = on_save_requested
        self.on_open_requested = on_open_requested
        self.on_new_requested = on_new_requested
        self._buttons: dict[str, tuple[float, float, float, float]] = {}
        self._component_rows: dict[str, tuple[float, float, float, float]] = {}
        self._category_buttons: dict[str, tuple[float, float, float, float]] = {}
        self._catalog_sections = build_catalog_sections(
            controller.catalog,
        )
        self._selected_category = ALL_SECTION
        self._component_scroll = 0
        self._hover_cell: tuple[int, int] | None = None
        self._hovered_catalog_id: str | None = None
        self._trace_dragging = False
        self._trace_cursor: tuple[float, float] | None = None
        self._current_clamp_dragging = False
        self._current_clamp_cursor: tuple[float, float] | None = None
        self._multimeter_probe_dragging: str | None = None
        self._multimeter_drag_cursor: tuple[float, float] | None = None
        self._multimeter_selector_angle = selector_angle_for_mode(controller.multimeter.mode)
        self._multimeter_flow_directions = (0, 0)
        self._flow_time = 0.0
        self._ui_scale = 1.0
        self._move_offset: tuple[int, int] | None = None
        self._move_origin: tuple[int, int] | None = None
        self._move_target: tuple[int, int] | None = None
        self._move_dragged = False
        self._grid_origin = (0.0, 0.0)
        self._cell_size = 24.0
        self._grid_rect = (0.0, 0.0, 0.0, 0.0)
        self._left_panel = (0.0, 0.0, 0.0, 0.0)
        self._right_panel = (0.0, 0.0, 0.0, 0.0)
        self._board_panel = (0.0, 0.0, 0.0, 0.0)

    def on_draw(self):
        self._draw_window_background(BACKGROUND)
        self._use_scaled_coordinates()
        self._buttons.clear()
        self._calculate_layout()
        self._draw_header()
        self._draw_component_catalog()
        self._draw_board()
        self._draw_desk_tools()
        self._draw_inspector()
        self._draw_status_bar()

    def _calculate_layout(self):
        width = self._logical_width
        height = self._logical_height
        self._ui_scale = 1.0
        panel_y = 54
        panel_height = max(400, height - 126)
        left_x = 20
        left_width = 232
        right_width = 226
        right_x = width - right_width - 20
        board_x = left_x + left_width + 12
        board_width = max(300, right_x - board_x - 12)

        self._left_panel = (left_x, panel_y, left_width, panel_height)
        self._right_panel = (
            right_x,
            panel_y,
            right_width,
            panel_height,
        )
        self._board_panel = (
            board_x,
            panel_y,
            board_width,
            panel_height,
        )

        board = self.controller.project.board
        desk_width = min(250.0, max(160.0, board_width * 0.28))
        available_width = board_width - desk_width - 40
        available_height = panel_height - 190
        self._cell_size = max(
            14.0,
            min(
                30.0,
                available_width / board.width,
                available_height / board.height,
            ),
        )
        grid_width = board.width * self._cell_size
        grid_height = board.height * self._cell_size
        self._grid_origin = (
            board_x + 12,
            panel_y + 104 + (available_height - grid_height) / 2,
        )
        self._grid_rect = (
            self._grid_origin[0],
            self._grid_origin[1],
            grid_width,
            grid_height,
        )

    def _draw_header(self):
        width = self._logical_width
        height = self._logical_height
        arcade.draw_lbwh_rectangle_filled(0, height - 72, width, 72, PANEL)
        arcade.draw_line(0, height - 72, width, height - 72, PANEL_EDGE, 1)
        arcade.draw_text(
            "ELECTRIC ENERGETICS",
            24,
            height - 38,
            TEXT,
            16,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        arcade.draw_text(
            "CIRCUIT STUDIO   /   ПРОЕКТИРОВАНИЕ ПЛАТ",
            26,
            height - 56,
            MUTED,
            9,
            font_name=UI_FONT_NAME,
        )

        button_y = height - 56
        button_width = 82
        gap = 8
        self._draw_button(
            "open",
            "ОТКРЫТЬ",
            width - 3 * (button_width + gap) + gap,
            button_y,
            button_width,
            34,
        )
        self._draw_button(
            "save",
            "СОХРАНИТЬ",
            width - 2 * (button_width + gap) + gap,
            button_y,
            button_width,
            34,
            highlighted=True,
        )
        self._draw_button(
            "new",
            "НОВЫЙ",
            width - button_width - 20,
            button_y,
            button_width,
            34,
        )

    def _draw_panel(self, bounds):
        arcade.draw_lbwh_rectangle_filled(*bounds, PANEL)
        arcade.draw_lbwh_rectangle_outline(*bounds, PANEL_EDGE, border_width=1)

    def _draw_button(
        self,
        name,
        label,
        x,
        y,
        width,
        height,
        *,
        highlighted=False,
        danger=False,
        icon_name=None,
    ):
        bounds = (x, y, width, height)
        self._buttons[name] = bounds
        fill = (61, 74, 66) if highlighted else (57, 40, 38) if danger else (31, 45, 50)
        label_color = DANGER if danger else TEXT
        arcade.draw_lbwh_rectangle_filled(*bounds, fill)
        arcade.draw_lbwh_rectangle_outline(
            *bounds,
            DANGER if danger else PANEL_EDGE,
            border_width=1,
        )
        label_x = x + width / 2
        font_size = 8
        if icon_name is not None:
            icon_size = min(16.0, height - 4)
            draw_icon(icon_name, x + 13, y + height / 2, icon_size)
            label_x += 6
            font_size = 7
        draw_fitted_text(
            label,
            label_x,
            y + height / 2,
            label_color,
            font_size,
            width - (28 if icon_name is not None else 10),
            anchor_x="center",
            anchor_y="center",
            bold=True,
        )
