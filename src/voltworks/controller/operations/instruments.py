"""Instrument operations."""

from voltworks.model.board import (
    Board,
)
from voltworks.model.electrical import (
    COMPONENT_PROFILES,
    MAX_INPUT_VOLTAGE_RMS,
    OPEN_CIRCUIT_RESISTANCE_OHM,
    are_board_points_connected,
)
from voltworks.model.instruments import (
    BoardProbe,
    MainsProbe,
    MultimeterMode,
)


class _InstrumentOperations:
    def set_multimeter_mode(self, mode):
        """Set one of the multimeter's supported measurement modes."""
        if self.multimeter.failed:
            self.status_message = "Мультиметр сгорел. Дождитесь замены."
            return False
        if not isinstance(mode, MultimeterMode):
            self.status_message = "Неизвестный режим мультиметра."
            return False
        self.multimeter.mode = mode
        self.status_message = f"Мультиметр: режим {mode.value}."
        self._check_multimeter_damage()
        return True

    def cycle_multimeter_mode(self, direction=1):
        """Rotate the multimeter selector to an adjacent mode."""
        if isinstance(direction, bool) or direction not in (-1, 1):
            self.status_message = "Направление переключателя некорректно."
            return False
        modes = tuple(MultimeterMode)
        current_index = modes.index(self.multimeter.mode)
        next_index = (current_index + direction) % len(modes)
        return self.set_multimeter_mode(modes[next_index])

    def set_multimeter_probe(
        self,
        color,
        location,
    ):
        """Place a lead on a board coordinate or an accessible mains contact."""
        if self.multimeter.failed:
            self.status_message = "Мультиметр сгорел. Дождитесь замены."
            return False
        if color not in ("red", "black"):
            self.status_message = "Неизвестный щуп мультиметра."
            return False
        if location is not None and not isinstance(
            location,
            (BoardProbe, MainsProbe),
        ):
            self.status_message = "Координаты щупа некорректны."
            return False
        if isinstance(location, BoardProbe):
            if not (0 <= location.x < self.project.board.width and 0 <= location.y < self.project.board.height):
                self.status_message = "Щуп находится за границами платы."
                return False
        if isinstance(location, MainsProbe) and location.socket_index == self.project.power_strip.socket_index:
            self.status_message = "Гнездо занято вилкой блока питания."
            return False

        if color == "red":
            self.multimeter.red_probe = location
        else:
            self.multimeter.black_probe = location
        self.status_message = f"{'Красный' if color == 'red' else 'Чёрный'} щуп перемещён."
        self._check_multimeter_damage()
        return True

    def multimeter_reading(self):
        """Return the display text supported by the current electrical model."""
        if self.multimeter.failed:
            return "FUSE"
        red = self.multimeter.red_probe
        black = self.multimeter.black_probe
        mode = self.multimeter.mode
        if red is None or black is None:
            return "---"

        if mode is MultimeterMode.AC_VOLTAGE:
            if (
                isinstance(red, MainsProbe)
                and isinstance(black, MainsProbe)
                and red.socket_index == black.socket_index
                and red.terminal_index != black.terminal_index
                and red.socket_index != self.project.power_strip.socket_index
            ):
                if not self.project.power_strip.switch_on:
                    return "0.0 V~"
                return f"{MAX_INPUT_VOLTAGE_RMS:.1f} V~"
            return "OL"

        if not isinstance(red, BoardProbe) or not isinstance(black, BoardProbe):
            return "OL"

        if mode is MultimeterMode.DC_VOLTAGE:
            red_voltage = self.simulation_result.voltage_at(red.layer, red.x, red.y)
            black_voltage = self.simulation_result.voltage_at(black.layer, black.x, black.y)
            if red_voltage is None or black_voltage is None:
                return "OL"
            return f"{red_voltage - black_voltage:+.2f} V"

        if mode is MultimeterMode.DC_CURRENT:
            red_current = self.simulation_result.current_at(red.layer, red.x, red.y)
            black_current = self.simulation_result.current_at(black.layer, black.x, black.y)
            if red_current is None or black_current is None:
                return "OL"
            return f"{max(red_current, black_current):.3f} A"

        if self.project.power_strip.switch_on:
            return "POWER ON"
        resistance = self._probe_resistance_ohms(red, black)
        if mode is MultimeterMode.CONTINUITY:
            return "BEEP" if resistance is not None and resistance <= 50.0 else "OPEN"
        return "OL" if resistance is None else f"{resistance:.1f} Ω"

    def _probe_resistance_ohms(
        self,
        red,
        black,
    ):
        board = self.project.board
        if are_board_points_connected(board, self.catalog, red, black):
            return 0.0
        for item in board.components:
            spec = self.catalog.get(item.component_id)
            if spec is None or len(spec.pads) != 2:
                continue
            pads = sorted(spec.pads, key=lambda pad: pad.index)
            profile = COMPONENT_PROFILES.get(item.component_id)
            if profile is None:
                continue
            first = Board.pad_position(item, pads[0], spec)
            second = Board.pad_position(item, pads[1], spec)
            probe_points = {(red.x, red.y), (black.x, black.y)}
            if probe_points == {first, second}:
                if item.component_id == "resistor":
                    resistance = item.resistance_ohm or profile.resistance_ohm
                elif item.component_id == "switch":
                    resistance = profile.resistance_ohm if item.switch_on else profile.open_resistance_ohm
                else:
                    resistance = profile.resistance_ohm
                if resistance is None or resistance >= OPEN_CIRCUIT_RESISTANCE_OHM:
                    return None
                return resistance
        return None

    def measurement_current_a(self):
        """Read current at the active measurement marker, when modelled."""
        position = self.measurement_position
        if position is None:
            return None
        return self.simulation_result.current_at(
            self.project.board.active_layer,
            *position,
        )

    def measurement_voltage_v(self):
        """Read DC voltage relative to the negative supply rail."""
        position = self.measurement_position
        if position is None:
            return None
        return self.simulation_result.voltage_at(
            self.project.board.active_layer,
            *position,
        )

    def _check_multimeter_damage(self):
        meter = self.multimeter
        red = meter.red_probe
        black = meter.black_probe
        if (
            meter.failed
            or meter.mode is MultimeterMode.AC_VOLTAGE
            or not self.project.power_strip.switch_on
            or not isinstance(red, MainsProbe)
            or not isinstance(black, MainsProbe)
            or red.socket_index != black.socket_index
            or red.terminal_index == black.terminal_index
        ):
            return False
        meter.failed = True
        self._multimeter_failure_remaining = self.BREAK_DURATION_SECONDS
        self.status_message = "Ну что за идея: 220 В AC на режиме DC? Мультиметр сгорел. Замена через пять секунд."
        return True

    def multimeter_failure_time_remaining(self):
        """Return the remaining automatic replacement time for the meter."""
        if not self.multimeter.failed:
            return None
        return self._multimeter_failure_remaining

    def _clear_multimeter_mains_probes(
        self,
        socket_index=None,
    ):
        """Release leads that still point at a socket after its state changes."""
        for color in ("red", "black"):
            probe = self.multimeter.red_probe if color == "red" else self.multimeter.black_probe
            if isinstance(probe, MainsProbe) and (socket_index is None or probe.socket_index == socket_index):
                if color == "red":
                    self.multimeter.red_probe = None
                else:
                    self.multimeter.black_probe = None

    def _clear_multimeter_probes(self):
        self.multimeter.red_probe = None
        self.multimeter.black_probe = None
