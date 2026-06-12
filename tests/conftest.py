"""Shared test doubles.

`FakeControl` satisfies `vcldrive.protocols.ControlHandle` with plain in-memory
data, so the position logic can be tested on any operating system without a GUI.
"""

from __future__ import annotations

from collections.abc import Sequence

from vcldrive.geometry import Rect


class FakeControl:
    """An in-memory control double for tests.

    Args:
        class_name: The window class name to report.
        rect: The control's screen rectangle.
        text: The control's window text.
        children: Descendant controls.
    """

    def __init__(
        self,
        class_name: str = "TControl",
        rect: Rect | None = None,
        text: str = "",
        children: Sequence["FakeControl"] | None = None,
    ) -> None:
        self._class_name = class_name
        self._rect = rect or Rect(top=0, left=0, right=10, bottom=10)
        self._text = text
        self._children = list(children or [])
        self.focused = False
        self.clicked = False
        self.typed: list[str] = []

    def class_name(self) -> str:
        return self._class_name

    def rect(self) -> Rect:
        return self._rect

    def text(self) -> str:
        return self._text

    def descendants(self) -> Sequence["FakeControl"]:
        return list(self._children)

    def set_focus(self) -> None:
        self.focused = True

    def click(self) -> None:
        self.clicked = True

    def type_text(self, text: str, *, with_spaces: bool = True) -> None:
        self.typed.append(text)
