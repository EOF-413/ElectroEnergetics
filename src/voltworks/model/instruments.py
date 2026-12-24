"""Workbench instruments and their model-side probe positions."""

from dataclasses import dataclass
from enum import Enum

from voltworks.model.board import VALID_LAYERS


class MultimeterMode(str, Enum):
    DC_VOLTAGE = "V="
    AC_VOLTAGE = "V~"
    DC_CURRENT = "A="
    RESISTANCE = "Ω"
    CONTINUITY = "BEEP"


@dataclass(frozen=True)
class BoardProbe:
    """A probe touching one board coordinate on a specific copper layer."""

    layer: int
    x: int
    y: int

    def __post_init__(self):
        if (
            isinstance(self.layer, bool)
            or not isinstance(self.layer, int)
            or self.layer not in VALID_LAYERS
            or isinstance(self.x, bool)
            or not isinstance(self.x, int)
            or isinstance(self.y, bool)
            or not isinstance(self.y, int)
        ):
            raise ValueError("Координаты щупа платы некорректны.")


@dataclass(frozen=True)
class MainsProbe:
    """A probe touching one of the two contacts in an extension socket."""

    socket_index: int
    terminal_index: int

    def __post_init__(self):
        if (
            isinstance(self.socket_index, bool)
            or not isinstance(self.socket_index, int)
            or not 0 <= self.socket_index < 3
            or isinstance(self.terminal_index, bool)
            or not isinstance(self.terminal_index, int)
            or self.terminal_index not in (0, 1)
        ):
            raise ValueError("Координаты щупа удлинителя некорректны.")


ProbeLocation = BoardProbe | MainsProbe | None


@dataclass
class Multimeter:
    """Portable meter state kept outside the editable board."""

    mode: MultimeterMode = MultimeterMode.DC_VOLTAGE
    red_probe: ProbeLocation = None
    black_probe: ProbeLocation = None
    failed: bool = False
