"""Tests for vcldrive.dialogs."""

from __future__ import annotations

from conftest import FakeControl

from vcldrive.dialogs import collect_dialog_text, matches_any


def test_collect_dialog_text_joins_caption_and_labels_lowercased() -> None:
    # Arrange
    mock_dialog = FakeControl(
        class_name="TMessageForm",
        text="Warning",
        children=[
            FakeControl(class_name="TStaticText", text="Enter the length"),
            FakeControl(class_name="TLabel", text="Field is required"),
            FakeControl(class_name="TButton", text="OK"),  # not a label marker
        ],
    )

    # Act
    actual = collect_dialog_text(mock_dialog)

    # Assert: caption + both labels, lowercased; the button text is excluded.
    assert actual == "warning enter the length field is required"


def test_matches_any_detects_a_hint_substring() -> None:
    # Arrange
    input_text = "warning enter the length"
    input_hints = ["введите длину", "length"]

    # Act
    actual = matches_any(input_text, input_hints)

    # Assert
    assert actual is True


def test_matches_any_returns_false_without_a_hit() -> None:
    # Arrange
    input_text = "operation completed successfully"
    input_hints = ["length", "required"]

    # Act
    actual = matches_any(input_text, input_hints)

    # Assert
    assert actual is False
