"""End-to-end simulated civilian swarm mission, simulation only.

Flow: arm nodes on the Legion Lab core -> mesh check / quarantine ->
deterministic task allocation -> nodes work their waypoints -> every
node returns to dock. Telemetry is recorded per tick and the report is
digest-pinned: same seed and inputs -> identical digest (replayable).

Faults: "estop" latches fleet SAFE_HOLD and aborts with no task result
claimed; "partition" cuts one node off — it is quarantined, gets no
task, and returns to dock locally while the rest complete.
"""
from __future__ import annotations

import random

from legion_lab import Phase, State
from legion_lab.sim import digest_of

from .allocation import Task, allocate
from .mesh import Mesh
from .node import Node

DEFAULT_TASKS = [
    Task("scout-1", 30.0, 10.0),
    Task("scout-2", 45.0, 25.0),
    Task("scout-3", 20.0, 40.0),
    Task("scout-4", 55.0, 45.0),
]


def make_nodes(seed: int = 42, count: int = 6) -> list[Node]:
    rng = random.Random(seed)
    nodes = []
    for i in range(count):
        nodes.append(Node(
            node_id=f"node-{i:02d}",
            x=round(5.0 + 8.0 * i + rng.uniform(-1.0, 1.0), 4),
            y=round(5.0 + rng.uniform(-1.0, 1.0), 4),
            battery_pct=round(90.0 - rng.uniform(0.0, 5.0), 4),
        ))
    return nodes


def run_swarm(*, seed: int = 42, node_count: int = 6,
              tasks: list[Task] | None = None,
              inject_fault: str | None = None) -> dict:
    tasks = list(tasks) if tasks is not None else list(DEFAULT_TASKS)
    nodes = make_nodes(seed, node_count)
    mesh = Mesh(nodes, radio_range_m=60.0)
    for node in nodes:
        node.safety.arm()
        node.safety.start()
        node.mission.transition(Phase.WORK)

    tick = 0
    telemetry: list[dict] = []

    def record() -> None:
        nonlocal tick
        for node in nodes:
            telemetry.append(node.telemetry(tick))
        tick += 1

    record()

    if inject_fault == "partition" and len(nodes) > 1:
        # Move the last node far away and cut its links: a real partition.
        far = nodes[-1]
        far.x, far.y = 500.0, 500.0
        for other in nodes[:-1]:
            mesh.cut(far.node_id, other.node_id)
    quarantined = mesh.refresh_quarantine()
    record()

    if inject_fault == "estop":
        for node in nodes:
            node.safety.estop()
        record()
        report = {"project": "swarm-os", "seed": seed,
                  "status": "ABORTED_SAFETY", "fault": "estop",
                  "nodes": len(nodes), "quarantined": quarantined,
                  "task_result": None, "telemetry_frames": len(telemetry),
                  "simulation_only": True}
        report["digest"] = digest_of({**report, "telemetry": telemetry})
        return report

    allocation = allocate(tasks, nodes)
    by_id = {n.node_id: n for n in nodes}
    completed: list[str] = []
    for task in tasks:
        node_id = allocation["assignments"][task.task_id]
        if node_id is None:
            continue
        node = by_id[node_id]
        for _ in range(200):
            if node.move_toward(task.x_m, task.y_m):
                completed.append(task.task_id)
                break
            if node.safety.state is State.SAFE_HOLD:
                break
        record()

    # Everyone goes home: working nodes and quarantined nodes alike.
    docked: list[str] = []
    for node in nodes:
        if node.return_to_dock():
            docked.append(node.node_id)
    record()

    held = sorted(n.node_id for n in nodes
                  if n.safety.state is State.SAFE_HOLD)
    status = "COMPLETE_WITH_QUARANTINE" if quarantined else "COMPLETE"
    if held:
        status = "ABORTED_SAFETY"
    report = {
        "project": "swarm-os", "seed": seed, "status": status,
        "nodes": len(nodes), "tasks": len(tasks),
        "assignments": allocation["assignments"],
        "unassigned": allocation["unassigned"],
        "completed_tasks": sorted(completed),
        "quarantined": quarantined,
        "docked": sorted(docked),
        "safe_hold_nodes": held,
        "final_battery_pct": {n.node_id: n.battery for n in nodes},
        "telemetry_frames": len(telemetry),
        "simulation_only": True,
    }
    report["digest"] = digest_of({**report, "telemetry": telemetry})
    return report
