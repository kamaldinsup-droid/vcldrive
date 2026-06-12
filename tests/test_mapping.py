"""Tests for vcldrive.mapping.

The scenario mirrors a real DevExpress form: a column of combo editors with a
band of look-alike material combos sitting in the middle. Mapping must skip that
band so the labelled roles above and below it still line up.
"""

from __future__ import annotations

from conftest import FakeControl

from vcldrive.geometry import Rect
from vcldrive.mapping import detect_row_clusters, map_by_order, order_controls


def _combo(top: int, left: int, name: str) -> FakeControl:
    """Build a combo-like fake at a given position, tagged via its text."""
    return FakeControl(
        class_name="TcxImageComboBox",
        rect=Rect(top=top, left=left, right=left + 100, bottom=top + 20),
        text=name,
    )


def test_order_controls_sorts_top_then_left() -> None:
    # Arrange
    input_lower = _combo(top=200, left=0, name="lower")
    input_upper = _combo(top=10, left=50, name="upper")
    input_upper_left = _combo(top=10, left=0, name="upper_left")

    # Act
    actual = order_controls([input_lower, input_upper, input_upper_left])

    # Assert
    assert [c.text() for c in actual] == ["upper_left", "upper", "lower"]


def test_detect_row_clusters_finds_the_material_band() -> None:
    # Arrange: four combos on one row (the band) plus two single-row combos.
    mock_band = [_combo(top=100, left=col, name=f"band{col}") for col in (0, 110, 220, 330)]
    mock_singles = [_combo(top=40, left=0, name="single_top"), _combo(top=160, left=0, name="single_bottom")]

    # Act
    actual = detect_row_clusters(mock_band + mock_singles, min_size=3, eps=8)

    # Assert
    assert len(actual) == 1
    assert {c.text() for c in actual[0]} == {"band0", "band110", "band220", "band330"}


def test_map_by_order_excludes_cluster_and_aligns_roles() -> None:
    # Arrange: rows top→bottom are
    #   row 0  -> "k_item"   (single)
    #   row 1  -> "group"    (single)
    #   row 2  -> "variant"  (single)
    #   row 3  -> "color"    (single)
    #   row 4  -> material band of 4 (to be excluded)
    #   row 5  -> "side"     (single)
    mock_singles = [
        _combo(top=0, left=0, name="k_item"),
        _combo(top=30, left=0, name="group"),
        _combo(top=60, left=0, name="variant"),
        _combo(top=90, left=0, name="color"),
        _combo(top=150, left=0, name="side"),
    ]
    mock_band = [_combo(top=120, left=col, name=f"band{col}") for col in (0, 110, 220, 330)]
    input_roles = ["k_item", "group", "variant", "color", "side"]

    # Act
    actual = map_by_order(
        mock_singles + mock_band,
        input_roles,
        exclude_cluster_min=3,
    )

    # Assert: every role binds to the same-named control; the band never leaks in.
    assert {role: ctrl.text() for role, ctrl in actual.items()} == {
        "k_item": "k_item",
        "group": "group",
        "variant": "variant",
        "color": "color",
        "side": "side",
    }


def test_map_by_order_ignores_surplus_controls() -> None:
    # Arrange
    mock_controls = [_combo(top=0, left=0, name="a"), _combo(top=20, left=0, name="b")]
    input_roles = ["only"]

    # Act
    actual = map_by_order(mock_controls, input_roles)

    # Assert
    assert list(actual) == ["only"]
    assert actual["only"].text() == "a"
