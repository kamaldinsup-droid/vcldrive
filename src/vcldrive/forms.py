"""The high-level entry point: a `Form` you connect to and drive.

`Form` wraps the root window control and offers the operations a caller needs:
find controls by class, map them to roles by relative order, build typed
control wrappers, click buttons by caption, screenshot, and check liveness.

It is constructed from any `ControlHandle`, so tests can drive it with a fake
root. `Form.connect` is the convenience constructor that finds a real window
through the pywinauto backend.
"""

from __future__ import annotations

from collections.abc import Sequence

from .controls import Button, ComboBox, NumericEdit, SendKeys
from .exceptions import ControlNotFoundError
from .keys import Keyboard
from .mapping import map_by_order
from .protocols import ControlHandle

#: Default class name for VCL push buttons.
DEFAULT_BUTTON_CLASS = "TBitBtn"


def _normalize_caption(text: str) -> str:
    """Lowercase and trim a caption for tolerant comparison."""
    return (text or "").strip().lower()


class Form:
    """A connected window you can inspect and drive.

    Args:
        root: The root window control.
        keyboard: Keyboard to use for typed controls. Created on first use when
            omitted, so a `Form` can be built off-Windows for inspection.
        send_keys: Optional override for the dropdown key sender, mainly for tests.
    """

    def __init__(
        self,
        root: ControlHandle,
        *,
        keyboard: Keyboard | None = None,
        send_keys: SendKeys | None = None,
    ) -> None:
        self._root = root
        self._keyboard = keyboard
        self._send_keys = send_keys

    @classmethod
    def connect(cls, class_name: str) -> "Form":
        """Connect to an open top-level window by its class name.

        Args:
            class_name: The window class to attach to.

        Returns:
            A `Form` bound to the matching window.

        Raises:
            FormNotFoundError: If no open window matches.
            BackendUnavailableError: If the pywinauto backend is unavailable.
        """
        from .backends.pywinauto_backend import connect_form

        return cls(connect_form(class_name))

    @property
    def root(self) -> ControlHandle:
        """Return the root window control."""
        return self._root

    @property
    def keyboard(self) -> Keyboard:
        """Return the keyboard, creating it on first use."""
        if self._keyboard is None:
            self._keyboard = Keyboard()
        return self._keyboard

    def controls_of_class(self, class_name: str) -> list[ControlHandle]:
        """Return every descendant control with the given class name.

        Args:
            class_name: The window class to collect.

        Returns:
            The matching controls, unordered.
        """
        return [c for c in self._root.descendants() if c.class_name() == class_name]

    def map_roles(
        self,
        class_name: str,
        roles: Sequence[str],
        *,
        exclude_cluster_min: int | None = None,
        eps: int = 8,
    ) -> dict[str, ControlHandle]:
        """Map controls of one class to roles by relative order.

        Args:
            class_name: The class of controls to map (for example a combo class).
            roles: Role names in the order they appear on screen.
            exclude_cluster_min: Skip a row-cluster of this size before mapping,
                or None to keep all controls. See `vcldrive.mapping.map_by_order`.
            eps: Row tolerance in pixels for cluster detection.

        Returns:
            A mapping from role name to control.
        """
        return map_by_order(
            self.controls_of_class(class_name),
            roles,
            exclude_cluster_min=exclude_cluster_min,
            eps=eps,
        )

    def combo(self, control: ControlHandle) -> ComboBox:
        """Wrap a control as a `ComboBox`."""
        if self._send_keys is not None:
            return ComboBox(control, self.keyboard, send_keys=self._send_keys)
        return ComboBox(control, self.keyboard)

    def numeric(self, control: ControlHandle) -> NumericEdit:
        """Wrap a control as a `NumericEdit`."""
        return NumericEdit(control, self.keyboard)

    def button(
        self,
        caption: str,
        *,
        class_name: str = DEFAULT_BUTTON_CLASS,
    ) -> Button:
        """Find a push button by its caption.

        Args:
            caption: The button text (matched case-insensitively after trimming).
            class_name: The button window class to search.

        Returns:
            A `Button` wrapper for the matching control.

        Raises:
            ControlNotFoundError: If no matching button exists.
        """
        wanted = _normalize_caption(caption)
        for control in self.controls_of_class(class_name):
            if _normalize_caption(control.text()) == wanted:
                return Button(control)
        raise ControlNotFoundError(
            f"No {class_name} button captioned {caption!r} was found on the form."
        )

    def is_alive(self) -> bool:
        """Report whether the form's window is still visible.

        Returns:
            True while the window exists and is visible. Useful to confirm that a
            modal editor closed after a successful commit.
        """
        is_visible = getattr(self._root, "is_visible", None)
        if callable(is_visible):
            try:
                return bool(is_visible())
            except Exception:
                return False
        return True

    def screenshot(self, path: str) -> bool:
        """Save a screenshot of the form — the reliable source of truth.

        On-screen state is the only trustworthy confirmation for owner-drawn
        controls, whose committed value is not readable as window text. This
        captures the form so a human or an image check can verify it.

        Args:
            path: Destination image path.

        Returns:
            True if the screenshot was saved, False if the backend could not
            capture it.
        """
        capture = getattr(self._root, "capture_image", None)
        if not callable(capture):
            return False
        try:
            self._root.set_focus()
            capture().save(path)
            return True
        except Exception:
            return False
