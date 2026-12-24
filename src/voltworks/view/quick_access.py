"""Handle single-press selection and double-press quick-access binding."""

from time import monotonic

from voltworks.view.keymap import QUICK_ACCESS_KEYS


class QuickAccessKeyHandler:
    """Route number keys to selection or a deliberate double-press binding."""

    DOUBLE_PRESS_SECONDS = 0.2

    def __init__(self, controller):
        self._controller = controller
        self._held_slot: int | None = None
        self._pending_slot: int | None = None
        self._pending_target_id: str | None = None
        self._pending_release_time = 0.0
        self._binding_press = False

    def on_key_press(
        self,
        symbol,
        hovered_target_id,
        selected_target_id,
    ):
        slot = QUICK_ACCESS_KEYS.get(symbol)
        if slot is None:
            self._clear_pending()
            return False
        if self._held_slot == slot:
            return True
        if self._held_slot is not None:
            self._clear_pending()

        now = monotonic()
        is_double_press = self._pending_slot == slot and now - self._pending_release_time <= self.DOUBLE_PRESS_SECONDS
        if self._pending_slot is not None and not is_double_press:
            self._clear_pending()
        self._held_slot = slot
        if is_double_press:
            target_id = hovered_target_id or self._pending_target_id or selected_target_id
            self._clear_pending()
            self._binding_press = True
            self._controller.bind_quick_access(slot, target_id)
        else:
            self._controller.activate_quick_access(slot)
            self._pending_target_id = hovered_target_id or selected_target_id
            self._pending_slot = slot
            self._pending_release_time = float("inf")
            self._binding_press = False
        return True

    def on_key_release(self, symbol):
        slot = QUICK_ACCESS_KEYS.get(symbol)
        if slot is None or self._held_slot != slot:
            return

        self._held_slot = None
        if self._binding_press:
            self._binding_press = False
            return
        if self._pending_slot == slot:
            self._pending_release_time = monotonic()

    def update(self):
        """Forget single-press history after the double-press window expires."""
        if self._pending_slot is not None and monotonic() - self._pending_release_time > self.DOUBLE_PRESS_SECONDS:
            self._clear_pending()

    def _clear_pending(self):
        self._pending_slot = None
        self._pending_target_id = None
        self._pending_release_time = 0.0
