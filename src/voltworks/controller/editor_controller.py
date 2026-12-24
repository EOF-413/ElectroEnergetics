"""Public controller facade for the circuit board editor."""

from voltworks.controller.operations.board_editing import _BoardEditingOperations
from voltworks.controller.operations.component_movement import _ComponentMovementOperations
from voltworks.controller.operations.components import _ComponentOperations
from voltworks.controller.operations.instruments import _InstrumentOperations
from voltworks.controller.operations.projects import _ProjectOperations
from voltworks.controller.operations.selection import _SelectionOperations
from voltworks.controller.operations.simulation import _SimulationOperations
from voltworks.controller.operations.state import _ControllerState
from voltworks.controller.operations.tracing import _TracingOperations


class EditorController(
    _SelectionOperations,
    _BoardEditingOperations,
    _TracingOperations,
    _InstrumentOperations,
    _ComponentOperations,
    _ComponentMovementOperations,
    _SimulationOperations,
    _ProjectOperations,
    _ControllerState,
):
    """Compose focused MVC controller operations behind one stable API."""
