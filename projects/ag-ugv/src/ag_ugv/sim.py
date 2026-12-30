"""End-to-end simulated mission: coverage + row following + UGV task.

Deterministic: same UGV, seed, and field -> identical report digest.
A safety fault aborts the mission as ABORTED_SAFETY with no task result
claimed from a failed run. Simulation only.
"""
from __future__ import annotations

from legion_lab.sim import digest_of

from .field import Field, Rect
from legion_lab.mission import Mission, Phase
from .navigation import coverage_fraction, coverage_waypoints, simulate_row_run
from legion_lab.safety import SafetyController
from .ugvs import TASKS, profile

DEFAULT_FIELD = Field(no_go=(Rect(40.0, 20.0, 55.0, 32.0),))  # e.g. pond buffer


def run_mission(slug: str, *, seed: int = 42, fld: Field = DEFAULT_FIELD,
                inject_fault: str | None = None) -> dict:
    prof = profile(slug)
    safety = SafetyController(speed_cap_mps=prof.speed_cap_mps)
    mission = Mission(safety)
    safety.arm()
    safety.start()
    mission.transition(Phase.WORK)

    if inject_fault == "estop":
        safety.estop()
    elif inject_fault == "geofence":
        safety.check_pose(inside_geofence=False, in_no_go=False, obstacle_distance_m=99.0)
    elif inject_fault == "obstacle":
        safety.check_pose(inside_geofence=True, in_no_go=False, obstacle_distance_m=0.5)

    if safety.state.value == "SAFE_HOLD":
        mission.transition(Phase.ABORTED_SAFETY)
        report = {"ugv": prof.name, "slug": slug, "seed": seed,
                  "status": "ABORTED_SAFETY", "fault": safety.fault,
                  "task_result": None, "simulation_only": True}
        report["digest"] = digest_of(report)
        return report

    waypoints = coverage_waypoints(fld)
    row = simulate_row_run(fld, safety, seed=seed)
    if safety.state.value == "SAFE_HOLD":
        mission.transition(Phase.ABORTED_SAFETY)
        report = {"ugv": prof.name, "slug": slug, "seed": seed,
                  "status": "ABORTED_SAFETY", "fault": safety.fault,
                  "task_result": None, "simulation_only": True}
        report["digest"] = digest_of(report)
        return report

    task = TASKS[slug](fld, safety, seed)
    mission.transition(Phase.RETURN)
    mission.transition(Phase.DOCKED)
    safety.complete()
    report = {
        "ugv": prof.name, "slug": slug, "seed": seed, "status": "COMPLETE",
        "coverage_waypoints": len(waypoints),
        "coverage_fraction": round(coverage_fraction(fld, waypoints), 4),
        "row_following": row, "task_result": task,
        "mission_history": mission.history, "simulation_only": True,
    }
    report["digest"] = digest_of(report)
    return report
