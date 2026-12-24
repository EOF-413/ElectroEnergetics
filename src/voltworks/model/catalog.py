"""Typed access to the source-derived component registry."""

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class ContactPad:
    """One source-defined contact pad on a component footprint."""

    x: int
    y: int
    index: int
    name: str | None = None


@dataclass(frozen=True)
class ComponentSpec:
    """Source facts plus separately marked application presentation data."""

    component_id: str
    source_class: str
    name: str
    category: str
    name_source: str | None
    width: int
    height: int
    pads: tuple[ContactPad, ...]
    description: str | None
    accent: tuple[int, int, int]


def load_catalog(path):
    """Load and validate localized catalog data from a JSON file."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("Каталог должен быть непустым JSON-списком.")

    catalog: dict[str, ComponentSpec] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Запись каталога должна быть JSON-объектом.")

        component_id = _required_text(entry, "id")
        width = _required_integer(entry, "width")
        height = _required_integer(entry, "height")
        source_class = _required_text(entry, "source_class")
        name = _required_text(entry, "name")
        category = _required_text(entry, "category")
        raw_pads = entry.get("pads")
        if not isinstance(raw_pads, list):
            raise ValueError(f"У компонента {component_id!r} нет списка pads.")

        pads = tuple(_parse_pad(component_id, pad) for pad in raw_pads)
        for pad in pads:
            if not (0 <= pad.x < width and 0 <= pad.y < height):
                raise ValueError(
                    f"Контакт {pad.index} компонента {component_id!r} находится за пределами его footprint."
                )
        if len({pad.index for pad in pads}) != len(pads):
            raise ValueError(f"У компонента {component_id!r} повторяется индекс контакта.")

        description = entry.get("description")
        if description is not None and not isinstance(description, str):
            raise ValueError(f"Описание компонента {component_id!r} должно быть строкой.")
        name_source = entry.get("name_source")
        if name_source is not None and not isinstance(name_source, str):
            raise ValueError(f"Источник имени {component_id!r} должен быть строкой.")

        spec = ComponentSpec(
            component_id=component_id,
            source_class=source_class,
            name=name,
            category=category,
            name_source=name_source,
            width=width,
            height=height,
            pads=pads,
            description=description,
            accent=_parse_color(entry.get("ui_accent"), component_id),
        )
        if component_id in catalog:
            raise ValueError(f"Повтор компонента {component_id!r}.")
        catalog[component_id] = spec

    return catalog


def _parse_pad(component_id, value):
    if not isinstance(value, dict):
        raise ValueError(f"Контакт компонента {component_id!r} повреждён.")
    name = value.get("name")
    if name is not None and not isinstance(name, str):
        raise ValueError(f"Название контакта компонента {component_id!r} повреждено.")
    return ContactPad(
        x=_required_integer(value, "x"),
        y=_required_integer(value, "y"),
        index=_required_integer(value, "index"),
        name=name,
    )


def _parse_color(value, component_id):
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"):
        raise ValueError(f"У компонента {component_id!r} некорректен ui_accent.")
    try:
        red = int(value[1:3], 16)
        green = int(value[3:5], 16)
        blue = int(value[5:7], 16)
    except ValueError as error:
        raise ValueError(f"У компонента {component_id!r} некорректен ui_accent.") from error
    return red, green, blue


def _required_text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"Поле {key!r} должно быть непустой строкой.")
    return value


def _required_integer(data, key):
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"Поле {key!r} должно быть целым числом.")
    return value
