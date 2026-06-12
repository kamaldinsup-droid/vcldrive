"""Typed wrappers around individual controls.

Each wrapper turns the raw key-and-click mechanics into one intention-revealing
method. They encode the techniques that make legacy DevExpress editors behave:

* `NumericEdit.set_value` types real key events and commits with Tab.
* `ComboBox.select_by_arrows` opens the dropdown with F4 and steps with arrows,
  which is the reliable path for owner-drawn lists with long Unicode items.
* `ComboBox.select_by_prefix` uses incremental-match typing for short items.

The wrappers depend only on `ControlHandle` and `Keyboard`, plus an injectable
`send_keys` callback for the global key strings used to drive dropdowns. That
keeps them straightforward to substitute in tests.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from .exceptions import BackendUnavailableError
from .keys import Keyboard
from .protocols import ControlHandle

#: Characters that pywinauto's ``send_keys`` treats as syntax and must escape.
_SEND_KEYS_SPECIAL = set("{}[]()+^%~")

SendKeys = Callable[[str], None]


def _default_send_keys(keystrokes: str) -> None:
    """Send a pywinauto key string, importing the backend lazily."""
    try:
        from pywinauto.keyboard import send_keys
    except ImportError as exc:  # pragma: no cover - exercised only off-Windows
        raise BackendUnavailableError(
            "Dropdown control needs pywinauto. Install with: pip install 'vcldrive[win32]'"
        ) from exc
    send_keys(keystrokes)


def inner_editor(control: ControlHandle) -> ControlHandle:
    """Return the editable inner child of a composite editor.

    DevExpress editors wrap their text in an ``InnerEdit``/``InnerText`` child.
    Reading and Unicode typing should target that child; if none exists, the
    control itself is returned.

    Args:
        control: The outer editor control.

    Returns:
        The inner editable control, or `control` when there is no inner child.
    """
    for child in control.descendants():
        name = child.class_name()
        if "InnerEdit" in name or "InnerText" in name:
            return child
    return control


def _escape_send_keys(text: str) -> str:
    """Escape characters that pywinauto's ``send_keys`` would interpret."""
    return "".join("{" + ch + "}" if ch in _SEND_KEYS_SPECIAL else ch for ch in text)


class NumericEdit:
    """A numeric editor (for example DevExpress ``TcxCalcEdit``).

    Args:
        control: The editor control handle.
        keyboard: The keyboard used to type and commit.
        settle: Seconds to wait after focusing and after committing.
    """

    def __init__(self, control: ControlHandle, keyboard: Keyboard, *, settle: float = 0.25) -> None:
        self._control = control
        self._keyboard = keyboard
        self._settle = settle

    def read(self) -> str:
        """Return the editor's current text."""
        return inner_editor(self._control).text().strip()

    def set_value(self, value: object) -> None:
        """Type and commit a value with real key events.

        The sequence is: focus, clear, type each character as a key event, then
        Tab to fire the editor's on-exit commit. This is the only path that
        reliably posts the value for a `TcxCalcEdit`.

        Args:
            value: The value to set. Stringified before typing; intended for
                digits and plain ASCII.
        """
        self._control.click()
        time.sleep(self._settle)
        self._keyboard.select_all_and_delete()
        self._keyboard.type_chars(str(value))
        time.sleep(self._settle)
        self._keyboard.press_tab()
        time.sleep(self._settle)


class ComboBox:
    """An image/text combo box (for example DevExpress ``TcxImageComboBox``).

    Args:
        control: The combo control handle.
        keyboard: The keyboard used for Tab commits.
        send_keys: Callback that sends a pywinauto key string. Injectable for
            tests; defaults to the real pywinauto sender.
        settle: Base settle time, in seconds, between steps.
    """

    def __init__(
        self,
        control: ControlHandle,
        keyboard: Keyboard,
        *,
        send_keys: SendKeys = _default_send_keys,
        settle: float = 0.3,
    ) -> None:
        self._control = control
        self._keyboard = keyboard
        self._send_keys = send_keys
        self._settle = settle

    def read(self) -> str:
        """Return the combo's current text."""
        return inner_editor(self._control).text().strip()

    def select_by_prefix(self, target: str, *, prefix_len: int = 16) -> None:
        """Select an item by typing a prefix and committing with Tab.

        A DevExpress combo jumps to the first item matching the typed prefix.
        Best for short, unambiguous items.

        Args:
            target: The item text to match.
            prefix_len: Number of leading characters to type.
        """
        self._control.click()
        time.sleep(self._settle)
        self._keyboard.select_all_and_delete()
        inner_editor(self._control).type_text(_escape_send_keys(target[:prefix_len]))
        time.sleep(self._settle)
        self._keyboard.press_tab()
        time.sleep(self._settle)

    def select_by_arrows(self, steps: int) -> None:
        """Select an item by opening the list and stepping with arrow keys.

        Opens the dropdown with F4, moves `steps` items (down for positive,
        up for negative) from the currently highlighted item, and confirms with
        Enter. The whole sequence runs in one call because the dropdown closes
        between separate key batches. This is the reliable path for owner-drawn
        lists with long Unicode items.

        Args:
            steps: Number of items to move relative to the current selection.
                Positive moves down, negative moves up, zero confirms in place.
        """
        self._control.set_focus()
        time.sleep(self._settle)
        self._send_keys("{F4}")
        time.sleep(self._settle + 0.2)
        if steps:
            direction = "DOWN" if steps > 0 else "UP"
            self._send_keys("{%s %d}" % (direction, abs(steps)))
            time.sleep(self._settle)
        self._send_keys("{ENTER}")
        time.sleep(self._settle)


class Button:
    """A push button (for example VCL ``TBitBtn``).

    Args:
        control: The button control handle.
    """

    def __init__(self, control: ControlHandle) -> None:
        self._control = control

    def click(self) -> None:
        """Click the button with a real mouse event."""
        self._control.click()
