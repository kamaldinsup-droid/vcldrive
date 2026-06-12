"""Tests for vcldrive.verify."""

from __future__ import annotations

import pytest

from vcldrive.verify import verify_write


class _Editor:
    """A fake editor that accepts a written value only after `commit_after` writes."""

    def __init__(self, commit_after: int = 1) -> None:
        self._commit_after = commit_after
        self._writes = 0
        self.value = ""

    def write(self, text: str) -> None:
        self._writes += 1
        if self._writes >= self._commit_after:
            self.value = text

    def read(self) -> str:
        return self.value


def test_verify_write_succeeds_on_first_attempt() -> None:
    # Arrange
    mock_editor = _Editor(commit_after=1)
    actual_sleeps: list[float] = []

    # Act
    actual = verify_write(
        mock_editor.write,
        mock_editor.read,
        "1600",
        sleeper=actual_sleeps.append,
    )

    # Assert
    assert actual is True
    assert mock_editor.value == "1600"
    assert len(actual_sleeps) == 1


def test_verify_write_retries_until_value_commits() -> None:
    # Arrange: the editor only "sticks" the value on the third write.
    mock_editor = _Editor(commit_after=3)

    # Act
    actual = verify_write(
        mock_editor.write,
        mock_editor.read,
        "450",
        attempts=3,
        sleeper=lambda _seconds: None,
    )

    # Assert
    assert actual is True
    assert mock_editor.value == "450"


def test_verify_write_fails_when_value_never_commits() -> None:
    # Arrange: needs four writes but only three attempts are allowed.
    mock_editor = _Editor(commit_after=4)

    # Act
    actual = verify_write(
        mock_editor.write,
        mock_editor.read,
        "999",
        attempts=3,
        sleeper=lambda _seconds: None,
    )

    # Assert
    assert actual is False


def test_verify_write_applies_normalize_to_both_sides() -> None:
    # Arrange: read-back is padded; a trimming normalize should still match.
    expected_value = "12"
    mock_reads = iter(["  12  "])

    # Act
    actual = verify_write(
        write=lambda _text: None,
        read=lambda: next(mock_reads),
        expected=expected_value,
        sleeper=lambda _seconds: None,
    )

    # Assert
    assert actual is True


def test_verify_write_rejects_non_positive_attempts() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError):
        verify_write(
            write=lambda _text: None,
            read=lambda: "",
            expected="x",
            attempts=0,
        )
