"""Tests for vcldrive.geometry."""

from __future__ import annotations

from vcldrive.geometry import Rect, same_row


def test_rect_reports_width_height_and_center() -> None:
    # Arrange
    input_rect = Rect(top=10, left=20, right=120, bottom=60)

    # Act / Assert
    assert input_rect.width == 100
    assert input_rect.height == 50
    assert input_rect.center == (70, 35)


def test_same_row_true_within_tolerance() -> None:
    # Arrange
    input_a = Rect(top=100, left=0, right=10, bottom=120)
    input_b = Rect(top=106, left=200, right=210, bottom=126)

    # Act
    actual = same_row(input_a, input_b, eps=8)

    # Assert
    assert actual is True


def test_same_row_false_outside_tolerance() -> None:
    # Arrange
    input_a = Rect(top=100, left=0, right=10, bottom=120)
    input_b = Rect(top=130, left=0, right=10, bottom=150)

    # Act
    actual = same_row(input_a, input_b, eps=8)

    # Assert
    assert actual is False
