"""Tracing operations."""

from voltworks.model.board import (
    Trace,
)


class _TracingOperations:
    def start_trace(self, x, y):
        """Begin a route with the trace tool or directly from a component pad."""
        board = self.project.board
        starts_at_pad = board.pad_at(x, y, self.catalog)
        if not self.trace_tool_selected and not starts_at_pad:
            self.status_message = "Сначала выберите инструмент «Дорожка»."
            return False

        if starts_at_pad and not self.trace_tool_selected:
            self.select_trace_tool()
        if not board.can_trace_point(x, y, self.catalog):
            self.status_message = "Начните дорожку на свободной клетке или контакте."
            return False
        self.pending_trace_points = ((x, y),)
        self.status_message = (
            "Ведите ЛКМ от контакта; отпускание зафиксирует дорожку."
            if starts_at_pad
            else "Ведите ЛКМ по плате; отпускание зафиксирует дорожку."
        )
        return True

    def extend_trace_to(self, x, y):
        """Extend the in-progress route with orthogonal grid cells."""
        if self.pending_trace_points is None:
            return False
        board = self.project.board
        if not 0 <= x < board.width or not 0 <= y < board.height:
            return False
        points = list(self.pending_trace_points)
        current_x, current_y = points[-1]
        while (current_x, current_y) != (x, y):
            delta_x = x - current_x
            delta_y = y - current_y
            if delta_x and (not delta_y or abs(delta_x) >= abs(delta_y)):
                next_x = current_x + (1 if delta_x > 0 else -1)
                next_y = current_y
            else:
                next_x = current_x
                next_y = current_y + (1 if delta_y > 0 else -1)
            next_point = (next_x, next_y)
            if not board.can_trace_point(*next_point, self.catalog):
                self.status_message = "Дорожка остановлена у корпуса компонента."
                break
            if next_point in points:
                points = points[: points.index(next_point) + 1]
            else:
                points.append(next_point)
            current_x, current_y = next_point
        self.pending_trace_points = tuple(points)
        return True

    def finish_trace(self, x=None, y=None):
        """Commit the drawn route even when it ends away from a contact pad."""
        if self.pending_trace_points is None:
            return False
        board = self.project.board
        if (x is None) != (y is None):
            self.pending_trace_points = None
            self.status_message = "Не удалось зафиксировать дорожку."
            return False
        requested_end: tuple[int, int] | None = None
        if x is not None and y is not None and 0 <= x < board.width and 0 <= y < board.height:
            requested_end = (x, y)
            self.extend_trace_to(x, y)
        points = self.pending_trace_points
        if points is None:
            self.status_message = "Прокладка дорожки отменена."
            return False
        trace = Trace(
            layer=board.active_layer,
            points=points,
        )
        if not board.add_trace(
            trace,
            self.catalog,
        ):
            self.pending_trace_points = None
            self.status_message = "Не удалось построить дорожку: маршрут некорректен."
            return False

        self.pending_trace_points = None
        self.is_dirty = True
        self.status_message = (
            "Дорожка построена до препятствия."
            if requested_end is not None and points[-1] != requested_end
            else "Дорожка зафиксирована. Продолжить можно с любой её точки."
        )
        self._run_simulation()
        return True

    def cancel_trace(self):
        """Cancel an unfinished mouse-drag route."""
        if self.pending_trace_points is not None:
            self.pending_trace_points = None
            self.status_message = "Прокладка дорожки отменена."

    def _clear_measurement_if_unwired(self):
        position = self.measurement_position
        if (
            position is not None
            and self.project.board.trace_at(
                *position,
                self.project.board.active_layer,
            )
            is None
        ):
            self.measurement_position = None
