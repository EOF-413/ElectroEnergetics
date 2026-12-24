"""Presentation groups for the component and tool catalog."""

ALL_SECTION = "Все"


def build_catalog_sections(
    catalog,
):
    """Group physical components by their displayed category."""
    sections: dict[str, list[str]] = {ALL_SECTION: list(catalog)}
    for component_id, spec in catalog.items():
        sections.setdefault(spec.category, []).append(component_id)
    return {name: tuple(items) for name, items in sections.items()}
