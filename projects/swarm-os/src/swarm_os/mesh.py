"""Simulated mesh links and partition quarantine, simulation only.

Nodes link to peers within radio range. A node that cannot reach the
coordinator through the mesh is partitioned and quarantined: it refuses
new tasks and coordinator commands, and may only return to dock locally.
When the link heals, quarantine clears — but a SAFE_HOLD never clears
itself; that still needs the core acknowledged named-operator reset.
"""
from __future__ import annotations

import math

from legion_lab import ValidationError

from .node import Node


class Mesh:
    def __init__(self, nodes: list[Node], *, radio_range_m: float = 60.0,
                 coordinator_id: str | None = None) -> None:
        if not nodes:
            raise ValidationError("mesh needs at least one node")
        if radio_range_m <= 0:
            raise ValidationError("radio_range_m must be positive")
        ids = [n.node_id for n in nodes]
        if len(set(ids)) != len(ids):
            raise ValidationError("duplicate node_id")
        self.nodes = {n.node_id: n for n in nodes}
        self.radio_range_m = radio_range_m
        self.coordinator_id = coordinator_id or ids[0]
        if self.coordinator_id not in self.nodes:
            raise ValidationError("coordinator not in mesh")
        self.cut_links: set[frozenset] = set()

    def cut(self, a: str, b: str) -> None:
        """Simulate a failed link between two nodes."""
        self.cut_links.add(frozenset((a, b)))

    def heal_all(self) -> None:
        self.cut_links.clear()

    def _linked(self, a: Node, b: Node) -> bool:
        if frozenset((a.node_id, b.node_id)) in self.cut_links:
            return False
        return math.hypot(a.x - b.x, a.y - b.y) <= self.radio_range_m

    def reachable(self) -> set[str]:
        """Node ids reachable from the coordinator (breadth-first)."""
        seen = {self.coordinator_id}
        frontier = [self.coordinator_id]
        while frontier:
            cur = self.nodes[frontier.pop()]
            for other in self.nodes.values():
                if other.node_id not in seen and self._linked(cur, other):
                    seen.add(other.node_id)
                    frontier.append(other.node_id)
        return seen

    def refresh_quarantine(self) -> list[str]:
        """Quarantine partitioned nodes; clear quarantine when healed.

        Returns sorted ids of currently quarantined nodes. Clearing
        quarantine does not reset SAFE_HOLD or restart motion.
        """
        reach = self.reachable()
        quarantined = []
        for node in self.nodes.values():
            node.quarantined = node.node_id not in reach
            if node.quarantined:
                quarantined.append(node.node_id)
        return sorted(quarantined)
