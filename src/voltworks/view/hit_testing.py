"""Shared hit-testing helpers for Arcade views."""


def point_in_bounds(
    bounds,
    x,
    y,
):
    left, bottom, width, height = bounds
    return left <= x <= left + width and bottom <= y <= bottom + height
