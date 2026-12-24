"""Classic, compact desktop interface for the shared board model."""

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
from .interactions import _ClassicEditorInteraction
from .theme import BACKGROUND, PANEL, PANEL_EDGE, TEXT


class ClassicEditorView(
    _ClassicEditorInteraction,
    _CatalogPanel,
    _BoardPanel,
    _InspectorPanel,
    _MultimeterPanel,
    ScaledCoordinateView,
    arcade.View,
):
    """Traditional tool-panel layout for the shared circuit project."""

    def __init__(
        self,
        controller,
        on_save_requested,
        on_open_requested,
        on_new_requested,
    ):
        super().__init__()
        self._initialize_scaled_coordinates(1280, 820)
        self.controller = controller
        self._quick_access_handler = QuickAccessKeyHandler(controller)
        self.on_save_requested = on_save_requested
        self.on_open_requested = on_open_requested
        self.on_new_requested = on_new_requested
        self._buttons: dict[str, tuple[float, float, float, float]] = {}
        self._rows: dict[str, tuple[float, float, float, float]] = {}
        self._category_buttons: dict[str, tuple[float, float, float, float]] = {}
        self._catalog_sections = build_catalog_sections(
            controller.catalog,
        )
        self._selected_category = ALL_SECTION
        self._hovered_catalog_id: str | None = None
        self._scroll = 0
        self._left_panel = (0.0, 0.0, 0.0, 0.0)
        self._right_panel = (0.0, 0.0, 0.0, 0.0)
        self._board_panel = (0.0, 0.0, 0.0, 0.0)
        self._grid_rect = (0.0, 0.0, 0.0, 0.0)
        self._grid_origin = (0.0, 0.0)
        self._cell_size = 24.0
        self._hover_cell: tuple[int, int] | None = None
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

    def on_draw(self):
        self._draw_window_background(BACKGROUND)
        self._use_scaled_coordinates()
        self._buttons.clear()
        self._layout()
        self._draw_toolbar()
        self._draw_catalog()
        self._draw_board()
        self._draw_desk_tools()
        self._draw_properties()
        self._draw_status()

    def _layout(self):
        height = self._logical_height
        width = self._logical_width
        self._ui_scale = 1.0
        panel_y = 48
        panel_height = height - 104
        left_x = 14
        left_width = 232
        right_width = 222
        right_x = width - right_width - 14
        work_x = left_x + left_width + 12
        work_width = right_x - work_x - 12
        self._left_panel = (left_x, panel_y, left_width, panel_height)
        self._right_panel = (
            right_x,
            panel_y,
            right_width,
            panel_height,
        )
        self._board_panel = (
            work_x,
            panel_y,
            work_width,
            panel_height,
        )

        board = self.controller.project.board
        desk_width = min(250.0, max(160.0, work_width * 0.28))
        available_grid_width = work_width - desk_width - 40.0
        self._cell_size = max(
            14.0,
            min(
                30.0,
                available_grid_width / board.width,
                (panel_height - 176) / board.height,
            ),
        )
        grid_width = self._cell_size * board.width
        grid_height = self._cell_size * board.height
        self._grid_origin = (
            work_x + 12,
            panel_y + 96 + (panel_height - 176 - grid_height) / 2,
        )
        self._grid_rect = (
            self._grid_origin[0],
            self._grid_origin[1],
            grid_width,
            grid_height,
        )

    def _draw_toolbar(self):
        width = self._logical_width
        height = self._logical_height
        arcade.draw_lbwh_rectangle_filled(0, height - 48, width, 48, (48, 65, 74))
        arcade.draw_text(
            "VOLTWORKS  /  CLASSIC",
            16,
            height - 31,
            (246, 248, 248),
            13,
            bold=True,
            font_name=UI_FONT_NAME,
        )
        draw_fitted_text(
            ("ЛКМ: выбор/размещение  ·  СКМ: перенос/поворот предпросмотра  ·  ПКМ: удалить"),
            18,
            height - 43,
            (191, 206, 207),
            8,
            width - 370,
        )
        button_width = 76
        gap = 6
        actions = (
            ("new", "НОВЫЙ"),
            ("open", "ОТКРЫТЬ"),
            ("save", "СОХРАНИТЬ"),
        )
        for index, (name, label) in enumerate(actions):
            x = width - (3 - index) * (button_width + gap) + gap
            bounds = (x, height - 40, button_width, 30)
            self._draw_button(name, label, bounds)

    def _draw_panel(self, bounds):
        arcade.draw_lbwh_rectangle_filled(*bounds, PANEL)
        arcade.draw_lbwh_rectangle_outline(*bounds, PANEL_EDGE, border_width=1)

    def _draw_button(
        self,
        name,
        label,
        bounds,
        *,
        danger=False,
        icon_name=None,
    ):
        self._buttons[name] = bounds
        fill = (242, 223, 219) if danger else (232, 237, 237)
        arcade.draw_lbwh_rectangle_filled(*bounds, fill)
        arcade.draw_lbwh_rectangle_outline(
            *bounds,
            (190, 119, 106) if danger else PANEL_EDGE,
            border_width=1,
        )
        label_x = bounds[0] + bounds[2] / 2
        font_size = 7
        if icon_name is not None:
            icon_size = min(16.0, bounds[3] - 4)
            draw_icon(
                icon_name,
                bounds[0] + 12,
                bounds[1] + bounds[3] / 2,
                icon_size,
            )
            label_x += 6
            font_size = 6
        draw_fitted_text(
            label,
            label_x,
            bounds[1] + bounds[3] / 2,
            TEXT,
            font_size,
            bounds[2] - (28 if icon_name is not None else 10),
            anchor_x="center",
            anchor_y="center",
            bold=True,
        )
