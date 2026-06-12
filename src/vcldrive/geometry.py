"""Geometric primitives for locating controls by their on-screen position.

Legacy forms rarely expose stable automation identifiers, so vcldrive reasons
about controls through their screen rectangles. This module keeps that reasoning
small and pure: a frozen `Rect` value object and a single same-row predicate.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Rect:
    """An axis-aligned screen rectangle in pixels.

    Attributes:
        top: Y coordinate of the upper edge.
        left: X coordinate of the left edge.
        right: X coordinate of the right edge.
        bottom: Y coordinate of the lower edge.
    """

    top: int
    left: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        """Return the rectangle width in pixels."""
        return self.right - self.left

    @property
    def height(self) -> int:
        """Return the rectangle height in pixels."""
        return self.bottom - self.top

    @property
    def center(self) -> tuple[int, int]:
        """Return the (x, y) midpoint of the rectangle."""
        return (self.left + self.width // 2, self.top + self.height // 2)


def same_row(first: Rect, second: Rect, eps: int = 8) -> bool:
    """Report whether two rectangles sit on the same visual row.

    Two controls count as co-rowed when their top edges differ by no more than
    `eps` pixels. The tolerance absorbs the small vertical jitter between
    sibling controls that a designer placed on one line.

    Args:
        first: The first rectangle.
        second: The second rectangle.
        eps: Maximum allowed difference between top edges, in pixels.

    Returns:
        True if the rectangles share a row within tolerance.
    """
    return abs(first.top - second.top) <= eps
