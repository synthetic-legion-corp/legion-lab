"""Deterministic civilian task allocation, simulation only.

Greedy nearest-eligible assignment: tasks in given order, nearest node
wins, ties break by node_id, so the same inputs always allocate the
same way. Quarantined, held, docked, or low-battery nodes are refused;
a task with no eligible node stays unassigned rather than forcing one.
Civilian work only (for example field scouting waypoints); nothing here
plans or directs any harmful payload.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from legion_lab import ValidationError

from .node import Node


@dataclass(frozen=True)
class Task:
    task_id: str
    x_m: float
    y_m: float
    kind: str = "scout_waypoint"

    def __post_init__(self) -> None:
        if not self.task_id.strip():
            raise ValidationError("task_id required")


def allocate(tasks: list[Task], nodes: list[Node]) -> dict:
    """Return {task_id: node_id or None} plus per-node assignment lists."""
    assignments: dict[str, str | None] = {}
    busy: set[str] = set()
    for task in tasks:
        candidates = [n for n in nodes
                      if n.node_id not in busy and n.eligible_for_task()]
        if not candidates:
            assignments[task.task_id] = None
            continue
        best = min(candidates,
                   key=lambda n: (math.hypot(task.x_m - n.x, task.y_m - n.y),
                                  n.node_id))
        assignments[task.task_id] = best.node_id
        best.task_id = task.task_id
        busy.add(best.node_id)
    return {"assignments": assignments,
            "unassigned": sorted(t for t, n in assignments.items() if n is None)}
