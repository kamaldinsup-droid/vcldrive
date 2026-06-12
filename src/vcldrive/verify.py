"""Write a value to a control and read it back, retrying until it sticks.

Many DevExpress editors accept a typed value only after a real commit — a focus
change, a Tab, or an Enter. A single write often leaves the on-screen value
unchanged, which surfaces later as a validation error. `verify_write` writes,
reads back, normalises both sides, and retries a bounded number of times.

The function takes its side effects as callables, so it has no dependency on any
GUI library and is fully unit-testable.
"""

from __future__ import annotations

import time
from collections.abc import Callable


def _default_normalize(value: str) -> str:
    """Trim surrounding whitespace; the common case for text comparison."""
    return value.strip()


def verify_write(
    write: Callable[[str], None],
    read: Callable[[], str],
    expected: object,
    *,
    normalize: Callable[[str], str] = _default_normalize,
    attempts: int = 3,
    delay: float = 0.3,
    sleeper: Callable[[float], None] = time.sleep,
) -> bool:
    """Write `expected`, read it back, and retry until they match.

    Args:
        write: Callback that writes the stringified value to the control.
        read: Callback that returns the control's current value.
        expected: The value to set. It is converted to `str` before writing.
        normalize: Normaliser applied to both expected and read-back values
            before comparison. Defaults to trimming whitespace.
        attempts: Maximum number of write-and-check attempts.
        delay: Seconds to wait after each write before reading back.
        sleeper: Sleep function, injectable so tests run without real delay.

    Returns:
        True if the control held the expected value within `attempts` tries,
        otherwise False.

    Raises:
        ValueError: If `attempts` is less than 1.
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    wanted = normalize(str(expected))
    for _ in range(attempts):
        write(str(expected))
        sleeper(delay)
        if normalize(read()) == wanted:
            return True
    return False
