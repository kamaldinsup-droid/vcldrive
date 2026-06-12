"""vcldrive — drive legacy Delphi/VCL and DevExpress Windows apps from Python.

The package separates pure position logic (mapping, verification, geometry,
dialog matching), which runs and tests anywhere, from the Windows backend that
actually moves the mouse and keyboard. Import the high-level `Form` to get
started; reach for the lower-level helpers when you need them.

Example:
    >>> from vcldrive import Form
    >>> form = Form.connect("TFrmItemEditor")
    >>> combos = form.map_roles(
    ...     "TcxImageComboBox", ["group", "variant", "color"], exclude_cluster_min=3
    ... )
    >>> form.combo(combos["group"]).select_by_prefix("Widgets")
    >>> form.numeric(form.map_roles("TcxCalcEdit", ["length"])["length"]).set_value(1600)
    >>> form.button("OK").click()
"""

from __future__ import annotations

from .controls import Button, ComboBox, NumericEdit, inner_editor
from .dialogs import collect_dialog_text, matches_any
from .exceptions import (
    BackendUnavailableError,
    ControlNotFoundError,
    FormNotFoundError,
    VclDriveError,
    VerificationError,
)
from .forms import Form
from .geometry import Rect, same_row
from .keys import Keyboard
from .mapping import detect_row_clusters, map_by_order, order_controls
from .protocols import ControlHandle
from .verify import verify_write

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # High-level
    "Form",
    # Controls
    "Button",
    "ComboBox",
    "NumericEdit",
    "inner_editor",
    # Keyboard
    "Keyboard",
    # Mapping
    "order_controls",
    "detect_row_clusters",
    "map_by_order",
    # Verification
    "verify_write",
    # Dialogs
    "collect_dialog_text",
    "matches_any",
    # Geometry & protocol
    "Rect",
    "same_row",
    "ControlHandle",
    # Exceptions
    "VclDriveError",
    "BackendUnavailableError",
    "FormNotFoundError",
    "ControlNotFoundError",
    "VerificationError",
]
