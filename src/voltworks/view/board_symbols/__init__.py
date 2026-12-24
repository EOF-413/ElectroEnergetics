"""Vector symbol entry point for board component footprints."""

from collections.abc import Callable

from voltworks.view.board_symbols.bjt_npn import draw as draw_npn
from voltworks.view.board_symbols.bjt_pnp import draw as draw_pnp
from voltworks.view.board_symbols.button import draw as draw_button
from voltworks.view.board_symbols.capacitor import draw as draw_capacitor
from voltworks.view.board_symbols.connector import draw as draw_connector
from voltworks.view.board_symbols.diode import draw as draw_diode
from voltworks.view.board_symbols.inductor import draw as draw_inductor
from voltworks.view.board_symbols.light_bulb import draw as draw_light_bulb
from voltworks.view.board_symbols.resistor import draw as draw_resistor
from voltworks.view.board_symbols.switch import draw as draw_switch

_DRAWERS: dict[str, Callable[..., None]] = {
    "resistor": draw_resistor,
    "capacitor": draw_capacitor,
    "inductor": draw_inductor,
    "diode": draw_diode,
    "bjt_npn": draw_npn,
    "bjt_pnp": draw_pnp,
    "switch": draw_switch,
    "button": draw_button,
    "light_bulb": draw_light_bulb,
    "connector": draw_connector,
}


def draw_board_symbol(
    component_id,
    center_x,
    center_y,
    size,
    color,
    *,
    switch_on=False,
):
    """Draw the dedicated vector symbol for one component."""
    if component_id == "switch":
        draw_switch(center_x, center_y, size, color, switch_on)
    else:
        _DRAWERS[component_id](center_x, center_y, size, color)
