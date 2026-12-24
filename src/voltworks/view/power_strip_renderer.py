"""Draw the external AC extension strip and its interactive controls."""

import arcade

from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.icons import draw_catalog_icon
from voltworks.view.text_layout import draw_fitted_text

Bounds = tuple[float, float, float, float]


def draw_power_strip(
    bounds,
    strip,
    simulation,
    *,
    dark_theme,
):
    """Render three sockets, a pilot lamp, and the mains switch."""
    panel, edge, text, muted, accent = (
        ((21, 31, 37), (42, 58, 65), (231, 239, 234), (135, 157, 158), (238, 164, 73))
        if dark_theme
        else (
            (244, 246, 246),
            (153, 166, 170),
            (35, 48, 55),
            (94, 111, 117),
            (211, 143, 50),
        )
    )
    x, y, width, height = bounds
    shadow = (15, 22, 25) if dark_theme else (181, 188, 188)
    arcade.draw_lbwh_rectangle_filled(x + 3, y - 3, width, height, shadow)
    arcade.draw_lbwh_rectangle_filled(*bounds, panel)
    arcade.draw_lbwh_rectangle_outline(*bounds, edge, border_width=1)
    arcade.draw_lbwh_rectangle_outline(
        x + 4,
        y + 4,
        width - 8,
        height - 8,
        edge,
        border_width=1,
    )
    draw_fitted_text(
        "СЕТЕВОЙ УДЛИНИТЕЛЬ   ·   220 В / 50 Гц",
        x + 10,
        y + height - 17,
        text,
        8,
        width - 20,
        bold=True,
    )

    lamp_center = (x + width * 0.09, y + height * 0.51)
    if strip.switch_on:
        arcade.draw_circle_filled(
            *lamp_center,
            16,
            (246, 174, 63) if dark_theme else (255, 223, 132),
        )
        arcade.draw_circle_outline(
            *lamp_center,
            18,
            (255, 218, 115),
            border_width=2,
        )
    arcade.draw_circle_filled(
        *lamp_center,
        15,
        (35, 48, 51) if dark_theme else (223, 230, 228),
    )
    arcade.draw_circle_outline(*lamp_center, 15, edge, border_width=1)
    draw_catalog_icon("light_bulb", *lamp_center, 21)
    draw_fitted_text(
        "ИНДИКАТОР",
        lamp_center[0],
        y + 15,
        muted,
        6,
        width * 0.2,
        anchor_x="center",
    )

    controls: dict[str, Bounds] = {}
    socket_y = y + height * 0.51
    socket_start = x + width * 0.37
    socket_spacing = width * 0.15
    for socket_index in range(strip.SOCKET_COUNT):
        center_x = socket_start + socket_spacing * socket_index
        socket_bounds = (center_x - 17, socket_y - 17, 34, 34)
        controls[f"power-socket-{socket_index}"] = socket_bounds
        selected = strip.socket_index == socket_index
        arcade.draw_circle_filled(
            center_x,
            socket_y,
            17,
            (35, 50, 53) if dark_theme else (218, 226, 224),
        )
        arcade.draw_circle_outline(
            center_x,
            socket_y,
            17,
            accent if selected else edge,
            border_width=2 if selected else 1,
        )
        arcade.draw_circle_filled(
            center_x,
            socket_y,
            12,
            (19, 27, 29) if dark_theme else (185, 195, 195),
        )
        if selected:
            arcade.draw_lbwh_rectangle_filled(
                center_x - 3.5,
                socket_y - 10,
                7,
                20,
                accent,
            )
            arcade.draw_line(
                center_x,
                socket_y + 9,
                center_x,
                socket_y + 15,
                accent,
                2,
            )
        else:
            arcade.draw_line(
                center_x - 4,
                socket_y - 3,
                center_x - 4,
                socket_y + 3,
                muted,
                2,
            )
            arcade.draw_line(
                center_x + 4,
                socket_y - 3,
                center_x + 4,
                socket_y + 3,
                muted,
                2,
            )
        arcade.draw_text(
            str(socket_index + 1),
            center_x,
            y + 16,
            text,
            8,
            anchor_x="center",
            font_name=UI_FONT_NAME,
        )

    switch_bounds = (x + width - 80, y + height * 0.51 - 15, 68, 30)
    controls["power-strip-switch"] = switch_bounds
    arcade.draw_lbwh_rectangle_filled(
        *switch_bounds,
        (59, 86, 71)
        if strip.switch_on and dark_theme
        else (224, 239, 226)
        if strip.switch_on
        else ((35, 50, 53) if dark_theme else (230, 234, 234)),
    )
    arcade.draw_lbwh_rectangle_outline(
        *switch_bounds,
        accent if strip.switch_on else edge,
        border_width=1,
    )
    arcade.draw_text(
        "ВКЛ" if strip.switch_on else "ВЫКЛ",
        switch_bounds[0] + switch_bounds[2] / 2,
        switch_bounds[1] + switch_bounds[3] / 2,
        text,
        8,
        anchor_x="center",
        anchor_y="center",
        bold=True,
        font_name=UI_FONT_NAME,
    )

    status = "ПИТАНИЕ ПОДАНО" if simulation.powered else simulation.status
    draw_fitted_text(
        status,
        x + width / 2,
        y + 2,
        muted,
        7,
        width - 12,
        anchor_x="center",
    )
    return controls


def draw_power_supply_cord(
    start,
    board_bounds,
    strip_bounds,
    socket_index,
    *,
    dark_theme,
):
    """Draw the external cable from the board supply to the extension strip."""
    if socket_index is None:
        return
    grid_left, grid_bottom, grid_width, _grid_height = board_bounds
    strip_x, strip_y, strip_width, strip_height = strip_bounds
    socket_x = strip_x + strip_width * 0.37 + socket_index * strip_width * 0.15
    socket_y = strip_y + strip_height * 0.51
    exit_y = grid_bottom - 5
    points = (
        start,
        (start[0], exit_y),
        (grid_left + grid_width / 2, exit_y),
        (grid_left + grid_width / 2, strip_y + strip_height + 5),
        (socket_x, strip_y + strip_height + 5),
        (socket_x, socket_y),
    )
    shadow = (22, 28, 28) if dark_theme else (74, 76, 69)
    cable = (216, 158, 89) if dark_theme else (160, 109, 50)
    for first, second in zip(points, points[1:]):
        arcade.draw_line(*first, *second, shadow, 5)
        arcade.draw_line(*first, *second, cable, 2)
