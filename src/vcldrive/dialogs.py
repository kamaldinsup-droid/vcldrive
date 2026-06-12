"""Recognise modal validation pop-ups by their text.

VCL apps signal a rejected input with a modal message box (a caption plus one or
more static labels). To react — re-enter a field, then retry — the caller first
needs to know what the dialog says. These helpers collect a dialog's visible text
and test it against a set of hint phrases. They are pure and operate over any
`ControlHandle`, so they unit-test without a GUI.
"""

from __future__ import annotations

from collections.abc import Iterable

from .protocols import ControlHandle

#: Class-name fragments that mark a control as a caption/label worth reading.
DEFAULT_LABEL_MARKERS: tuple[str, ...] = ("Static", "Label")


def collect_dialog_text(
    dialog: ControlHandle,
    *,
    label_markers: Iterable[str] = DEFAULT_LABEL_MARKERS,
) -> str:
    """Gather a dialog's visible text into one lowercased string.

    The result combines the dialog's own window text with the text of every
    descendant whose class name contains one of `label_markers`. Lowercasing
    makes downstream hint matching case-insensitive.

    Args:
        dialog: The dialog control.
        label_markers: Class-name fragments that identify caption/label controls.

    Returns:
        The combined, lowercased, whitespace-normalised text.
    """
    markers = tuple(label_markers)
    parts: list[str] = [dialog.text()]
    for child in dialog.descendants():
        if any(marker in child.class_name() for marker in markers):
            parts.append(child.text())
    return " ".join(part.strip() for part in parts if part and part.strip()).lower()


def matches_any(text: str, hints: Iterable[str]) -> bool:
    """Report whether `text` contains any of the given hint phrases.

    Args:
        text: The text to search, expected to be already lowercased.
        hints: Phrases to look for. Each is lowercased before matching.

    Returns:
        True if at least one hint is a substring of `text`.
    """
    return any(hint.lower() in text for hint in hints)
