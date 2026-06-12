"""Low-level win32 keyboard primitives.

These primitives encode the hard-won detail of driving DevExpress editors:

* A `TcxCalcEdit` (numeric editor) commits a value only when it is typed with
  real per-character key events and then loses focus with Tab. Convenience APIs
  that set the window text leave the on-screen value unposted, which later
  surfaces as a validation error.
* A `TcxImageComboBox` is most reliable to drive by opening its dropdown with F4
  and moving with arrow keys, because long Unicode items are awkward to match by
  incremental typing.

This module imports ``win32api``/``win32con`` lazily, so importing vcldrive on a
non-Windows machine (for example to run the pure-logic tests) never fails.
"""

from __future__ import annotations

import time
from typing import Any

from .exceptions import BackendUnavailableError


def _win32() -> tuple[Any, Any]:
    """Import and return the (win32api, win32con) pair, or raise a clear error."""
    try:
        import win32api
        import win32con
    except ImportError as exc:  # pragma: no cover - exercised only off-Windows
        raise BackendUnavailableError(
            "Keyboard control needs pywin32. Install with: pip install 'vcldrive[win32]'"
        ) from exc
    return win32api, win32con


class Keyboard:
    """Sends real OS-level key events with tunable timing.

    Args:
        tap_pause: Seconds to wait after each key tap.
    """

    def __init__(self, tap_pause: float = 0.03) -> None:
        self._tap_pause = tap_pause
        self._api, self._con = _win32()

    def tap(self, virtual_key: int) -> None:
        """Press and release a single virtual key.

        Args:
            virtual_key: A Windows virtual-key code.
        """
        self._api.keybd_event(virtual_key, 0, 0, 0)
        self._api.keybd_event(virtual_key, 0, self._con.KEYEVENTF_KEYUP, 0)
        time.sleep(self._tap_pause)

    def select_all_and_delete(self) -> None:
        """Clear an editor with Ctrl+A then Delete."""
        api, con = self._api, self._con
        api.keybd_event(con.VK_CONTROL, 0, 0, 0)
        api.keybd_event(ord("A"), 0, 0, 0)
        api.keybd_event(ord("A"), 0, con.KEYEVENTF_KEYUP, 0)
        api.keybd_event(con.VK_CONTROL, 0, con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.05)
        self.tap(con.VK_DELETE)

    def type_chars(self, text: str) -> None:
        """Type ASCII/digit characters with real per-character key events.

        This is the input path that commits a `TcxCalcEdit`. It resolves each
        character to a virtual key with ``VkKeyScan`` and taps it.

        Args:
            text: The characters to type. Intended for digits and plain ASCII.
        """
        for char in str(text):
            virtual_key = self._api.VkKeyScan(char) & 0xFF
            self.tap(virtual_key)

    def press_tab(self) -> None:
        """Tap Tab to move focus and trigger an editor's on-exit commit."""
        self.tap(self._con.VK_TAB)

    def press_enter(self) -> None:
        """Tap Enter."""
        self.tap(self._con.VK_RETURN)

    def press_escape(self) -> None:
        """Tap Escape."""
        self.tap(self._con.VK_ESCAPE)
