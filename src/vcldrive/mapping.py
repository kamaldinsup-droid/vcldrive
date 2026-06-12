"""Map UI controls to logical roles by relative order, not pixel coordinates.

Legacy DevExpress and VCL forms often present several controls of the same class
(for example four `TcxImageComboBox` editors stacked in a column) with no stable
automation id to tell them apart. Identifying them by absolute pixel position is
brittle: it breaks the moment the window moves or the screen resolution changes.

This module identifies them by *relative order* — top to bottom, then left to
right — which survives those changes. It also detects rows where several
same-class controls cluster together (a grid-like group of look-alike fields)
so the caller can exclude that cluster before assigning roles.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .geometry import same_row
from .protocols import ControlHandle


def order_controls(controls: Iterable[ControlHandle]) -> list[ControlHandle]:
    """Return controls sorted top to bottom, then left to right.

    Args:
        controls: The controls to order.

    Returns:
        A new list in reading order.
    """
    return sorted(controls, key=lambda c: (c.rect().top, c.rect().left))


def detect_row_clusters(
    controls: Iterable[ControlHandle],
    *,
    min_size: int = 3,
    eps: int = 8,
) -> list[list[ControlHandle]]:
    """Group controls that share a visual row into clusters.

    A cluster is a set of `min_size` or more controls whose top edges fall within
    `eps` pixels of each other. Such a row is usually a band of look-alike fields
    (for example a material picker split into several columns) rather than the
    labelled inputs a caller wants to address one by one.

    Args:
        controls: The controls to inspect.
        min_size: Minimum number of co-rowed controls to count as a cluster.
        eps: Row tolerance in pixels.

    Returns:
        A list of clusters, each a list of controls in reading order. Rows with
        fewer than `min_size` members are not returned.
    """
    ordered = order_controls(controls)
    clusters: list[list[ControlHandle]] = []
    consumed: set[int] = set()
    for anchor in ordered:
        if id(anchor) in consumed:
            continue
        row = [c for c in ordered if same_row(anchor.rect(), c.rect(), eps)]
        if len(row) >= min_size:
            clusters.append(row)
            consumed.update(id(c) for c in row)
    return clusters


def map_by_order(
    controls: Iterable[ControlHandle],
    roles: Sequence[str],
    *,
    exclude_cluster_min: int | None = None,
    eps: int = 8,
) -> dict[str, ControlHandle]:
    """Assign ordered controls to named roles, one by one.

    Roles are bound to controls in reading order: the first role to the
    top-left-most control, and so on. Surplus controls beyond the number of roles
    are ignored; roles beyond the number of controls are left unassigned.

    When `exclude_cluster_min` is set, controls that belong to a row-cluster of
    that size or larger are removed before assignment. This lets you skip a band
    of look-alike fields that sits between the inputs you care about, so roles on
    both sides of the cluster still line up correctly.

    Args:
        controls: The candidate controls (typically all of one class).
        roles: The role names to assign, in the order they appear on screen.
        exclude_cluster_min: Cluster size to exclude, or None to keep everything.
        eps: Row tolerance in pixels, used only for cluster detection.

    Returns:
        A mapping from role name to control. A role is present only if a control
        was available for it.
    """
    ordered = order_controls(controls)
    if exclude_cluster_min is not None:
        clustered: set[int] = set()
        for cluster in detect_row_clusters(ordered, min_size=exclude_cluster_min, eps=eps):
            clustered.update(id(c) for c in cluster)
        ordered = [c for c in ordered if id(c) not in clustered]
    return {role: control for role, control in zip(roles, ordered)}
