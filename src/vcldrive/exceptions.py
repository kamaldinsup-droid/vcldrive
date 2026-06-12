"""Exception hierarchy for vcldrive.

All errors raised by the library derive from `VclDriveError`, so callers can
catch the whole family with a single ``except``.
"""

from __future__ import annotations


class VclDriveError(Exception):
    """Base class for every vcldrive error."""


class BackendUnavailableError(VclDriveError):
    """Raised when a Windows backend is required but its dependencies are absent."""


class FormNotFoundError(VclDriveError):
    """Raised when no top-level window matches the requested class name."""


class ControlNotFoundError(VclDriveError):
    """Raised when a required control or role is missing from a form."""


class VerificationError(VclDriveError):
    """Raised when a value will not commit after the allowed number of retries."""
