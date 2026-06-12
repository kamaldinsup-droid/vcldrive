#!/usr/bin/env python3
"""Drive a DevExpress item-editor form end to end with vcldrive.

This example is drawn from a real-world case: a proprietary, closed-source
manufacturing ERP whose order form is a Delphi/VCL window with DevExpress
editors. The form has no automation ids, several look-alike combo editors, and a
numeric editor that rejects values typed any way but real key events. Names here
are generic; the techniques are the ones that make such forms behave.

The flow:
    1. Connect to the form by window class.
    2. Map the combo editors to roles by relative order, excluding the middle
       band of look-alike "material" combos.
    3. Pick a group (prefix typing) and a variant (arrow stepping).
    4. Set length and quantity with committing key events.
    5. Screenshot for proof, then click OK with a retry if the form complains
       that the length is missing.

Run:
    python erp_accessory_form.py --group "Widgets" --variant-steps 7 \
        --length 1600 --qty 1 --color "00 White" --side "Bottom" --commit
"""

from __future__ import annotations

import argparse
import sys
import time

from vcldrive import Form
from vcldrive.backends.pywinauto_backend import find_window_by_class
from vcldrive.dialogs import collect_dialog_text, matches_any

#: Window class of the item-editor form (rename for your own app).
FORM_CLASS = "TFrmItemEditor"

#: Class of the modal validation message box this app raises.
MESSAGE_CLASS = "TMessageForm"

#: Phrases that mean "the length field is empty", matched case-insensitively.
LENGTH_REQUIRED_HINTS = ("enter the length", "length", "введите длину")

#: Combo roles in top-to-bottom screen order, skipping the material band.
COMBO_ROLES = ["anchor", "group", "variant", "color", "side"]


def dismiss_modal_and_check_length(form: Form) -> bool:
    """Return True if a length-required modal is open and was dismissed.

    Args:
        form: The connected item-editor form.

    Returns:
        True if a length-required dialog was found and closed (caller should
        re-enter the length and retry). False if no such dialog is present.
    """
    dialog = find_window_by_class(MESSAGE_CLASS)
    if dialog is None:
        return False
    if not matches_any(collect_dialog_text(dialog), LENGTH_REQUIRED_HINTS):
        return False
    # Confirm the dialog with Enter on the focused window.
    dialog.set_focus()
    form.keyboard.press_enter()
    time.sleep(0.3)
    return True


def add_item(
    *,
    group: str,
    variant_steps: int,
    length: int,
    qty: int,
    color: str | None,
    side: str | None,
    commit: bool,
) -> bool:
    """Fill the item-editor form and optionally commit it.

    Args:
        group: Group name to select by prefix.
        variant_steps: Arrow steps from the current variant to the target.
        length: Length in millimetres.
        qty: Quantity.
        color: Optional color to select by prefix.
        side: Optional side to select by prefix.
        commit: Whether to click OK after filling, with a length retry.

    Returns:
        True if the form was filled (and committed, when requested).
    """
    form = Form.connect(FORM_CLASS)

    # 1) Map the combo editors by relative order, skipping the 3+ control band.
    combos = form.map_roles("TcxImageComboBox", COMBO_ROLES, exclude_cluster_min=3)

    # 2) Group by prefix; let the dependent variant list rebuild.
    form.combo(combos["group"]).select_by_prefix(group)
    time.sleep(0.4)

    # 3) Variant by arrow stepping, in a single dropdown session.
    if variant_steps:
        form.combo(combos["variant"]).select_by_arrows(variant_steps)

    if color and "color" in combos:
        form.combo(combos["color"]).select_by_prefix(color)
    if side and "side" in combos:
        form.combo(combos["side"]).select_by_prefix(side)

    # 4) Numeric fields AFTER the variant is chosen (changing it resets sizes).
    #    Width is intentionally left untouched: it follows from the variant.
    length_edit = form.map_roles("TcxCalcEdit", ["length", "width"])["length"]
    form.numeric(length_edit).set_value(length)

    qty_edit = form.map_roles("TcxSpinEdit", ["qty"]).get("qty")
    if qty_edit is not None:
        form.numeric(qty_edit).set_value(qty)

    # 5) Proof, then commit with a length retry.
    form.screenshot("item_form.png")

    if not commit:
        print("Filled (commit disabled).")
        return True

    for attempt in range(3):
        form.button("OK").click()
        time.sleep(0.4)
        if not dismiss_modal_and_check_length(form):
            if not form.is_alive():
                print("Form closed — item committed.")
                return True
            print("Form still open without a dialog — stopping.")
            return False
        print(f"Length-required dialog (attempt {attempt + 1}) — re-entering length.")
        form.numeric(length_edit).set_value(length)
    print("Out of retries — length would not commit.")
    return False


def main() -> int:
    """Parse arguments and drive the form."""
    parser = argparse.ArgumentParser(description="Drive a DevExpress item-editor form.")
    parser.add_argument("--group", required=True, help="Group name (prefix match).")
    parser.add_argument("--variant-steps", type=int, default=0, help="Arrow steps to the variant.")
    parser.add_argument("--length", type=int, required=True, help="Length in millimetres.")
    parser.add_argument("--qty", type=int, default=1, help="Quantity.")
    parser.add_argument("--color", default=None, help="Color (prefix match).")
    parser.add_argument("--side", default=None, help="Side (prefix match).")
    parser.add_argument("--commit", action="store_true", help="Click OK after filling.")
    args = parser.parse_args()

    ok = add_item(
        group=args.group,
        variant_steps=args.variant_steps,
        length=args.length,
        qty=args.qty,
        color=args.color,
        side=args.side,
        commit=args.commit,
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
