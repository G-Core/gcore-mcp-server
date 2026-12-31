"""Classify SDK methods as read, write or destructive from their names.

The classification is derived from the method name (the last path segment), so
new SDK methods are classified automatically on upgrade. ``OVERRIDES`` corrects
the few names where the verb is misleading. The golden catalog snapshot
(``tests/snapshots/catalog.json``) records the class of every method, so a
reviewer sees any change of classification in the SDK-bump diff.
"""

from __future__ import annotations

from enum import Enum
from typing import Final


class Access(str, Enum):
    """What calling a method does to the account."""

    READ = "read"
    """No side effects: list, get, lookup, validate, estimate…"""

    WRITE = "write"
    """Creates or changes resources without losing anything. This includes
    changes that interrupt a service but can be undone: power actions, detach,
    disable, toggle, resize."""

    DESTRUCTIVE = "destructive"
    """Deletes or overwrites something the user can't get back: a resource, its
    data, its settings or a credential."""


POLL_SUFFIX: Final[str] = "_and_poll"

# Verb prefixes (first word of the method name) with no side effects.
_READ_PREFIXES: Final[tuple[str, ...]] = (
    "list",
    "get",
    "check",
    "lookup",
    "estimate",
    "preview",
    "export",
    "download",
    "validate",
    "prevalidate",
    "poll",
)

# Verb prefixes that delete or overwrite something the user can't get back.
# Changes that only interrupt a service (power actions, detach, disable, toggle,
# resize, upgrade) are writes. If routine changes need approval too, users turn
# approval off, and then nothing guards the real deletes.
_DESTRUCTIVE_PREFIXES: Final[tuple[str, ...]] = (
    "delete",
    "remove",
    "purge",
    "clear",
    # Rebuild wipes the boot disk. Revert drops the data or rules added since
    # the saved state.
    "rebuild",
    "revert",
    # Whatever the new version leaves out is gone.
    "replace",
    "recreate",
    # The old credential stops working for good.
    "regenerate",
    "refresh_secret",
)

# Full method path → access, for names whose verb is misleading.
OVERRIDES: Final[dict[str, Access]] = {
    # Gives every server a new image, SSH key and user data: a rebuild that wipes
    # the servers, despite the mild verb.
    "cloud.gpu_baremetal.clusters.apply_settings": Access.DESTRUCTIVE,
    "cloud.gpu_baremetal.clusters.servers.apply_settings": Access.DESTRUCTIVE,
    # Scaling down deletes servers and erases their local storage. Unlike
    # Kubernetes nodes, GPU servers keep state.
    "cloud.gpu_baremetal.clusters.resize": Access.DESTRUCTIVE,
    # The resize action scales the cluster down in the same way.
    "cloud.gpu_virtual.clusters.action": Access.DESTRUCTIVE,
    # Disabling DNSSEC deletes the signing keys. While the registrar still
    # publishes the DS record, validating resolvers can't resolve the zone.
    "dns.zones.dnssec.update": Access.DESTRUCTIVE,
    # Deletes the port to create a floating IP; a failure can lose the address.
    "cloud.ports.convert": Access.DESTRUCTIVE,
    # Can replace or remove the password: the old one is gone, like a regenerate.
    "storage.sftp_storages.update": Access.DESTRUCTIVE,
    # Drops cached copies only: the CDN fetches them from the origin again,
    # which is what a deploy needs. No data is lost, so it's a write.
    "cdn.cdn_resources.purge": Access.WRITE,
    # Settings that can be set back: a dropped member or port can be re-added,
    # a rule's old values restored. Nothing is lost.
    "cloud.load_balancers.pools.members.replace": Access.WRITE,
    "cloud.reserved_fixed_ips.vip.connected_ports.replace": Access.WRITE,
    "cloud.security_groups.rules.replace": Access.WRITE,
    "cloud.load_balancers.l7_policies.rules.replace": Access.WRITE,
}


def method_verb(full_name: str) -> str:
    """Return the method part of ``full_name`` without an ``_and_poll`` suffix."""
    verb = full_name.rsplit(".", 1)[-1]
    if verb.endswith(POLL_SUFFIX):
        verb = verb[: -len(POLL_SUFFIX)]
    return verb


def _matches(verb: str, prefixes: tuple[str, ...]) -> bool:
    return any(verb == p or verb.startswith(p + "_") for p in prefixes)


def classify(full_name: str) -> Access:
    """Classify an SDK method path such as ``cloud.instances.delete``."""
    # Overrides cover the *_and_poll variant too (same request, then a wait).
    base = full_name.removesuffix("_and_poll")
    if base in OVERRIDES:
        return OVERRIDES[base]
    verb = method_verb(full_name)
    if _matches(verb, _DESTRUCTIVE_PREFIXES):
        return Access.DESTRUCTIVE
    if _matches(verb, _READ_PREFIXES):
        return Access.READ
    return Access.WRITE
