"""Project model and compatible JSON persistence."""

import json
import math
from dataclasses import asdict
from pathlib import Path

from voltworks.model.board import Board, PlacedComponent, Trace
from voltworks.model.electrical import PowerStrip


class Project:
    """A named board shared by the Classic and Modern applications."""

    FORMAT_VERSION = 1

    def __init__(
        self,
        board=None,
        power_strip=None,
    ):
        self.board = board if board is not None else Board()
        self.power_strip = power_strip if power_strip is not None else PowerStrip()
        self.name = "Новый проект"
        self._validate_power_connection()

    def save(self, path):
        """Save this project to the shared UTF-8 JSON format."""
        self._validate_power_connection()
        board = self.board
        data = {
            "version": self.FORMAT_VERSION,
            "name": self.name,
            "power_strip": {
                "switch_on": self.power_strip.switch_on,
                "socket_index": self.power_strip.socket_index,
            },
            "board": {
                "width": board.width,
                "height": board.height,
                "active_layer": board.active_layer,
                "components": [asdict(component) for component in board.components],
                "traces": [
                    {
                        "layer": trace.layer,
                        "points": [list(point) for point in trace.points],
                    }
                    for trace in board.traces
                ],
            },
        }
        Path(path).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path):
        """Load a project and reject unsupported or malformed JSON data."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Файл проекта должен содержать JSON-объект.")
        version = _read_integer(data, "version")
        if version != cls.FORMAT_VERSION:
            raise ValueError("Версия файла проекта не поддерживается.")

        board_data = data.get("board")
        if not isinstance(board_data, dict):
            raise ValueError("В файле проекта отсутствует корректная плата.")
        components_data = board_data.get("components")
        if not isinstance(components_data, list):
            raise ValueError("Список компонентов платы повреждён.")

        components = [_parse_component(item) for item in components_data]
        traces_data = board_data.get("traces", [])
        if not isinstance(traces_data, list):
            raise ValueError("Список дорожек платы повреждён.")
        traces = [_parse_trace(item) for item in traces_data]
        width = _read_integer(board_data, "width")
        height = _read_integer(board_data, "height")
        active_layer = _read_integer(board_data, "active_layer")
        if active_layer not in (0, 1):
            raise ValueError("Неизвестный слой платы.")

        name = data.get("name", "Новый проект")
        if not isinstance(name, str):
            raise ValueError("Имя проекта должно быть строкой.")
        power_strip = _parse_power_strip(data.get("power_strip"))

        project = cls(
            Board(
                width=width,
                height=height,
                active_layer=active_layer,
                components=components,
                traces=traces,
            ),
            power_strip,
        )
        project.name = name
        return project

    def _validate_power_connection(self):
        if self.power_strip.socket_index is not None and not any(
            item.component_id == "connector" for item in self.board.components
        ):
            raise ValueError("Нельзя подключить вилку без блока питания на плате.")


def _parse_component(value):
    if not isinstance(value, dict):
        raise ValueError("Некорректная запись компонента.")

    allowed_keys = {
        "component_id",
        "x",
        "y",
        "rotation",
        "value",
        "layer",
        "resistance_ohm",
        "load_power_w",
        "rated_power_w",
        "supply_output_voltage_v",
        "switch_on",
        "failed",
    }
    if not set(value).issubset(allowed_keys):
        raise ValueError("В записи компонента есть неизвестные поля.")

    component_id = value.get("component_id")
    component_value = value.get("value", "")
    if not isinstance(component_id, str) or not component_id:
        raise ValueError("У компонента должен быть задан идентификатор.")
    if not isinstance(component_value, str):
        raise ValueError("Значение компонента должно быть строкой.")

    return PlacedComponent(
        component_id=component_id,
        x=_read_integer(value, "x"),
        y=_read_integer(value, "y"),
        rotation=_read_integer(value, "rotation", default=0),
        value=component_value,
        layer=_read_integer(value, "layer", default=0),
        resistance_ohm=_read_optional_resistance(value, component_id),
        supply_output_voltage_v=_read_float(
            value,
            "supply_output_voltage_v",
            default=12.0,
        ),
        switch_on=_read_boolean(value, "switch_on", default=False),
        failed=_read_boolean(value, "failed", default=False),
    )


def _parse_power_strip(value):
    if value is None:
        return PowerStrip()
    if not isinstance(value, dict) or not set(value).issubset({"switch_on", "socket_index"}):
        raise ValueError("Настройки удлинителя повреждены.")
    switch_on = _read_boolean(value, "switch_on", default=False)
    socket_index = value.get("socket_index")
    if socket_index is not None and (isinstance(socket_index, bool) or not isinstance(socket_index, int)):
        raise ValueError("Номер гнезда удлинителя должен быть целым числом.")
    return PowerStrip(switch_on=switch_on, socket_index=socket_index)


def _parse_trace(value):
    if not isinstance(value, dict) or set(value) != {"layer", "points"} or not isinstance(value.get("points"), list):
        raise ValueError("Некорректная запись дорожки.")

    points = tuple(_parse_point(point) for point in value["points"])
    return Trace(
        layer=_read_integer(value, "layer"),
        points=points,
    )


def _parse_point(value):
    if (
        not isinstance(value, list)
        or len(value) != 2
        or any(isinstance(coordinate, bool) or not isinstance(coordinate, int) for coordinate in value)
    ):
        raise ValueError("Координаты дорожки должны быть целыми числами.")
    return value[0], value[1]


def _read_integer(data, key, *, default=None):
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"Поле {key!r} должно быть целым числом.")
    return value


def _read_float(
    data,
    key,
    *,
    default,
):
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Поле {key!r} должно быть конечным числом.")
    return float(value)


def _read_optional_resistance(
    data,
    component_id,
):
    value = data.get("resistance_ohm")
    if value is None:
        return 1_000.0 if component_id == "resistor" else None
    resistance = _read_float(data, "resistance_ohm", default=1_000.0)
    if component_id != "resistor" or resistance < 1 or resistance > 1_000_000:
        raise ValueError("Сопротивление можно задавать только резистору и от 1 до 1 МОм.")
    return resistance


def _read_boolean(
    data,
    key,
    *,
    default,
):
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise ValueError(f"Поле {key!r} должно быть логическим.")
    return value
