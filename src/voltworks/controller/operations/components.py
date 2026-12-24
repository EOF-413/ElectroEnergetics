"""Component operations."""

import math

from voltworks.model.board import (
    MAX_RESISTANCE_OHM,
    MIN_RESISTANCE_OHM,
)
from voltworks.model.electrical import (
    COMPONENT_PROFILES,
    MAX_OUTPUT_VOLTAGE,
    MIN_OUTPUT_VOLTAGE,
)


class _ComponentOperations:
    def toggle_power_strip(self):
        """Toggle AC power to the extension strip and its pilot lamp."""
        strip = self.project.power_strip
        strip.switch_on = not strip.switch_on
        self.is_dirty = True
        self.status_message = "Удлинитель включён." if strip.switch_on else "Удлинитель выключен."
        self._check_multimeter_damage()
        self._run_simulation()
        return strip.switch_on

    def toggle_selected_switch(self):
        """Toggle an ideal two-terminal board switch."""
        item = self.selected_item
        if item is None or item.component_id != "switch":
            self.status_message = "Выберите выключатель на плате."
            return False
        if item.failed:
            self.status_message = "Неисправный выключатель нельзя переключить."
            return False
        item.switch_on = not item.switch_on
        self.is_dirty = True
        self.status_message = "Выключатель на плате включён." if item.switch_on else "Выключатель на плате выключен."
        self._run_simulation()
        return True

    def plug_into_socket(self, socket_index):
        """Insert the power-supply plug into one of the strip's three sockets."""
        if (
            isinstance(socket_index, bool)
            or not isinstance(socket_index, int)
            or not 0 <= socket_index < self.project.power_strip.SOCKET_COUNT
        ):
            self.status_message = "В удлинителе только три отверстия."
            return False
        if not any(item.component_id == "connector" for item in self.project.board.components):
            self.status_message = "Сначала установите блок питания на плату."
            return False
        old_socket = self.project.power_strip.socket_index
        if old_socket is not None and old_socket != socket_index:
            self._clear_multimeter_mains_probes(old_socket)
        self._clear_multimeter_mains_probes(socket_index)
        self.project.power_strip.socket_index = socket_index
        self.is_dirty = True
        self.status_message = f"Вилка вставлена в отверстие {socket_index + 1}."
        self._run_simulation()
        return True

    def unplug_power_supply(self):
        """Remove the power-supply plug from the extension strip."""
        strip = self.project.power_strip
        if strip.socket_index is None:
            self.status_message = "Вилка блока питания уже вынута."
            return False
        self._clear_multimeter_mains_probes(strip.socket_index)
        strip.socket_index = None
        self.is_dirty = True
        self.status_message = "Вилка блока питания вынута из удлинителя."
        self._run_simulation()
        return True

    def adjust_supply_output_voltage(self, delta):
        """Set the supply voltage while keeping its fixed output-power rating."""
        item = self.selected_item
        if item is None or item.component_id != "connector":
            self.status_message = "Выберите блок питания на плате."
            return False
        if item.failed:
            self.status_message = "Сначала замените неисправный блок питания."
            return False
        if isinstance(delta, bool) or not isinstance(delta, (int, float)) or not math.isfinite(delta):
            self.status_message = "Шаг напряжения должен быть конечным числом."
            return False
        voltage = min(
            MAX_OUTPUT_VOLTAGE,
            max(MIN_OUTPUT_VOLTAGE, item.supply_output_voltage_v + delta),
        )
        if voltage == item.supply_output_voltage_v:
            return True
        item.supply_output_voltage_v = round(voltage, 2)
        self.is_dirty = True
        self.status_message = f"Выход блока питания: {voltage:g} В DC."
        self._run_simulation()
        return True

    def adjust_selected_resistance(self, delta):
        """Adjust the resistance of the selected resistor."""
        item = self.selected_item
        if item is None or item.component_id != "resistor":
            self.status_message = "Выберите резистор на плате."
            return False
        if item.failed:
            self.status_message = "Сначала замените неисправный резистор."
            return False
        if isinstance(delta, bool) or not isinstance(delta, (int, float)) or not math.isfinite(delta):
            self.status_message = "Шаг сопротивления должен быть конечным числом."
            return False
        current = item.resistance_ohm or COMPONENT_PROFILES["resistor"].resistance_ohm
        resistance = min(
            MAX_RESISTANCE_OHM,
            max(MIN_RESISTANCE_OHM, current + delta),
        )
        if resistance == current:
            return True
        item.resistance_ohm = float(round(resistance, 2))
        self.is_dirty = True
        self.status_message = f"Сопротивление резистора: {item.resistance_ohm:g} Ом."
        self._run_simulation()
        return True

    def adjust_selected_load_power(self, delta):
        """Reject attempts to change the fixed model parameters."""
        self.status_message = "Сопротивление и потребление заданы моделью и не изменяются."
        return False

    def adjust_selected_power_rating(self, delta):
        """Reject attempts to change the fixed model parameters."""
        self.status_message = "Допустимая мощность задана моделью и не изменяется."
        return False

    def replace_selected_component(self):
        """Restore a broken component after the extension strip is switched off."""
        item = self.selected_item
        if item is None or not item.failed:
            self.status_message = "Выберите неисправный компонент для замены."
            return False
        if id(item) in self._component_failure_timers:
            self.status_message = "Дождитесь окончания анимации повреждения."
            return False
        if self.project.power_strip.switch_on:
            self.status_message = "Выключите удлинитель перед заменой компонента."
            return False
        self._component_failure_timers.pop(id(item), None)
        item.failed = False
        self.is_dirty = True
        self.status_message = f"{self.catalog[item.component_id].name} заменён."
        self._run_simulation()
        return True

    def component_failure_time_remaining(
        self,
        item,
    ):
        """Return the remaining damage-animation time for a broken board component."""
        return self._component_failure_timers.get(id(item))
