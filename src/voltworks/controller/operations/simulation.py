"""Simulation operations."""

from voltworks.model.board import (
    Board,
)
from voltworks.model.electrical import (
    simulate_board,
)
from voltworks.model.instruments import (
    Multimeter,
    MultimeterMode,
)


class _SimulationOperations:
    def _run_simulation(self):
        result = simulate_board(
            self.project.board,
            self.catalog,
            self.project.power_strip,
        )
        newly_failed = [item for item in result.failed_loads if not item.failed]
        if result.failed_supply is not None and not result.failed_supply.failed:
            newly_failed.append(result.failed_supply)
        if newly_failed:
            for item in newly_failed:
                item.failed = True
                self._component_failure_timers[id(item)] = self.BREAK_DURATION_SECONDS
            self.is_dirty = True
            failed_supply = result.failed_supply is not None
            damaged_name = self.catalog[newly_failed[0].component_id].name
            self.status_message = (
                f"Эй! {damaged_name} сгорел. {result.status} Замените его вручную после анимации."
                if failed_supply
                else f"Осторожнее! {damaged_name} сгорел по мощности. Компонент останется на плате."
            )
            result = simulate_board(
                self.project.board,
                self.catalog,
                self.project.power_strip,
            )
        self.simulation_result = result

    def update(self, delta_time):
        """Advance damage effects without replacing failed board components."""
        if delta_time <= 0:
            return
        active_item_ids = {id(item) for item in self.project.board.components}
        self._component_failure_timers = {
            item_id: remaining
            for item_id, remaining in self._component_failure_timers.items()
            if item_id in active_item_ids
        }
        for item_id, remaining in tuple(self._component_failure_timers.items()):
            remaining -= delta_time
            if remaining <= 0:
                del self._component_failure_timers[item_id]
            else:
                self._component_failure_timers[item_id] = remaining

        if self.multimeter.failed:
            self._multimeter_failure_remaining -= delta_time
            if self._multimeter_failure_remaining <= 0:
                self.multimeter = Multimeter(
                    mode=MultimeterMode.AC_VOLTAGE,
                    red_probe=self.multimeter.red_probe,
                    black_probe=self.multimeter.black_probe,
                )
                self._multimeter_failure_remaining = 0.0
                self.status_message = "Мультиметр заменён. Щупы сохранены; выбран режим V~."

    def _has_connected_trace(self, item):
        spec = self.catalog[item.component_id]
        pads = {Board.pad_position(item, pad, spec) for pad in spec.pads}
        return any(any(point in pads for point in trace.points) for trace in self.project.board.traces)
