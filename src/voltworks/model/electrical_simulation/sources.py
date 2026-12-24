"""Mains and power-strip models."""

import math
from dataclasses import dataclass
from typing import ClassVar

MAX_INPUT_VOLTAGE_RMS = 220.0
MAX_OUTPUT_VOLTAGE = 24.0
MIN_OUTPUT_VOLTAGE = 1.0
MAX_OUTPUT_POWER_W = 24.0
SUPPLY_EFFICIENCY = 0.85


@dataclass(frozen=True)
class ACSource:
    """Ideal sinusoidal source with voltage expressed as an RMS value."""

    rms_voltage: float = 220.0
    frequency: float = 50.0
    phase: float = 0.0

    def __post_init__(self):
        if (
            not math.isfinite(self.rms_voltage)
            or self.rms_voltage < 0
            or not math.isfinite(self.frequency)
            or self.frequency <= 0
            or not math.isfinite(self.phase)
        ):
            raise ValueError("Параметры AC-источника некорректны.")

    def instantaneous_voltage(self, time_seconds):
        """Return the instantaneous voltage for a simulation timestamp."""
        if not math.isfinite(time_seconds):
            raise ValueError("Время симуляции должно быть конечным.")
        peak_voltage = self.rms_voltage * math.sqrt(2)
        angle = 2 * math.pi * self.frequency * time_seconds + self.phase
        return peak_voltage * math.sin(angle)


@dataclass
class PowerStrip:
    """Three-socket AC extension strip with a switched pilot lamp."""

    SOCKET_COUNT: ClassVar[int] = 3
    pilot_lamp_power_w: ClassVar[float] = 0.5

    switch_on: bool = False
    socket_index: int | None = None

    def __post_init__(self):
        if not isinstance(self.switch_on, bool):
            raise ValueError("Состояние выключателя должно быть логическим.")
        if self.socket_index is not None and (
            isinstance(self.socket_index, bool)
            or not isinstance(self.socket_index, int)
            or not 0 <= self.socket_index < self.SOCKET_COUNT
        ):
            raise ValueError("В удлинителе выбрано несуществующее отверстие.")
