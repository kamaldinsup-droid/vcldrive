"""A win32 backend adapter built on pywinauto.

`PywinautoControl` wraps a pywinauto win32 wrapper and exposes it as a
`ControlHandle`. The module-level `connect_form` and `find_window_by_class`
helpers locate top-level windows by class name. pywinauto is imported lazily so
the rest of vcldrive stays importable without it.
"""

from __future__ import annotations

from collections.abc import Sequence

from ..exceptions import BackendUnavailableError, FormNotFoundError
from ..geometry import Rect


def _desktop_factory():  # type: ignore[no-untyped-def]
    """Return pywinauto's ``Desktop`` class, or raise a clear error."""
    try:
        from pywinauto import Desktop
    except ImportError as exc:  # pragma: no cover - exercised only off-Windows
        raise BackendUnavailableError(
            "The pywinauto backend needs pywinauto and pywin32. "
            "Install with: pip install 'vcldrive[win32]'"
        ) from exc
    return Desktop


class PywinautoControl:
    """Adapt a pywinauto win32 wrapper to the `ControlHandle` protocol.

    Args:
        wrapper: A pywinauto control wrapper.
    """

    def __init__(self, wrapper: object) -> None:
        self._wrapper = wrapper

    def class_name(self) -> str:
        """Return the control's window class name."""
        return str(self._wrapper.class_name())

    def rect(self) -> Rect:
        """Return the control's screen rectangle."""
        r = self._wrapper.rectangle()
        return Rect(top=r.top, left=r.left, right=r.right, bottom=r.bottom)

    def text(self) -> str:
        """Return the control's window text, or an empty string on failure."""
        try:
            return self._wrapper.window_text() or ""
        except Exception:
            return ""

    def descendants(self) -> Sequence["PywinautoControl"]:
        """Return all descendant controls, wrapped."""
        return [PywinautoControl(c) for c in self._wrapper.descendants()]

    def set_focus(self) -> None:
        """Give the control keyboard focus."""
        self._wrapper.set_focus()

    def click(self) -> None:
        """Click the control with a real mouse event."""
        self._wrapper.click_input()

    def type_text(self, text: str, *, with_spaces: bool = True) -> None:
        """Send Unicode key events to the control."""
        self._wrapper.type_keys(text, with_spaces=with_spaces, pause=0.02)

    def is_visible(self) -> bool:
        """Report whether the control is currently visible."""
        try:
            return bool(self._wrapper.is_visible())
        except Exception:
            return False

    def capture_image(self):  # type: ignore[no-untyped-def]
        """Return a PIL image of the control (pywinauto ``capture_as_image``)."""
        return self._wrapper.capture_as_image()

    @property
    def wrapper(self) -> object:
        """Return the underlying pywinauto wrapper for backend-specific calls."""
        return self._wrapper


def connect_form(class_name: str) -> PywinautoControl:
    """Return the first open top-level window with the given class name.

    Args:
        class_name: The window class to look for (for example ``"TFrmItemEditor"``).

    Returns:
        The matching window, wrapped as a `PywinautoControl`.

    Raises:
        FormNotFoundError: If no open window matches.
        BackendUnavailableError: If pywinauto is not installed.
    """
    desktop = _desktop_factory()(backend="win32")
    for window in desktop.windows():
        try:
            if window.class_name() == class_name:
                return PywinautoControl(window)
        except Exception:
            continue
    raise FormNotFoundError(f"No top-level window with class {class_name!r} is open.")


def find_window_by_class(class_name: str) -> PywinautoControl | None:
    """Return the first visible top-level window with the given class, or None.

    Unlike `connect_form`, this never raises on a missing window — useful for
    polling for a modal dialog that may or may not be present.

    Args:
        class_name: The window class to look for.

    Returns:
        The matching visible window, or None.
    """
    desktop = _desktop_factory()(backend="win32")
    for window in desktop.windows():
        try:
            if window.class_name() == class_name and window.is_visible():
                return PywinautoControl(window)
        except Exception:
            continue
    return None
