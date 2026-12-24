"""Central lookup for component definitions."""

from . import (
    bjt_npn,
    bjt_pnp,
    button,
    capacitor,
    connector,
    diode,
    inductor,
    light_bulb,
    resistor,
    switch,
)

COMPONENTS = {
    "resistor": resistor,
    "capacitor": capacitor,
    "inductor": inductor,
    "diode": diode,
    "bjt_npn": bjt_npn,
    "bjt_pnp": bjt_pnp,
    "switch": switch,
    "button": button,
    "light_bulb": light_bulb,
    "connector": connector,
}
COMPONENT_PROFILES = {component_id: component.PROFILE for component_id, component in COMPONENTS.items()}


def component_resistance_ohm(item):
    component = COMPONENTS.get(item.component_id)
    if component is None:
        return None
    return component.resistance_ohm(item)
