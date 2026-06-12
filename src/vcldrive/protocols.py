"""The minimal control interface vcldrive needs from a UI backend.

vcldrive never imports a GUI library directly in its core logic. Instead it
talks to controls through `ControlHandle`. The shipped pywinauto backend
implements this protocol; tests implement a trivial fake. Anything that
satisfies the protocol works, which keeps the position logic testable on any
operating system.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from .geometry import Rect


@runtime_checkable
class ControlHandle(Protocol):
    """A backend-agnostic view of a single native control."""

    def class_name(self) -> str:
        """Return the window class name (for example ``"TcxImageComboBox"``)."""
        ...

    def rect(self) -> Rect:
        """Return the control's screen rectangle."""
        ...

    def text(self) -> str:
        """Return the control's current window text."""
        ...

    def descendants(self) -> Sequence["ControlHandle"]:
        """Return the control's descendant controls (recursively)."""
        ...

    def set_focus(self) -> None:
        """Give the control keyboard focus."""
        ...

    def click(self) -> None:
        """Click the control with a real mouse event at its center."""
        ...

    def type_text(self, text: str, *, with_spaces: bool = True) -> None:
        """Send Unicode key events to the control.

        Args:
            text: The text to type.
            with_spaces: Whether to preserve space characters.
        """
        ...
