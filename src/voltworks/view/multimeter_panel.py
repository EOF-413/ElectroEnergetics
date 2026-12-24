"""Shared workbench panel composed from tool drawing and interaction."""

from voltworks.view.multimeter_drawing import _MultimeterDrawing
from voltworks.view.multimeter_interaction import _MultimeterInteraction


class _MultimeterPanel(_MultimeterInteraction, _MultimeterDrawing):
    """Expose workbench tools through one view mixin."""
