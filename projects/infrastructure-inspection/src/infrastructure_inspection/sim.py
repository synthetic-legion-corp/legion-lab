"""Civilian infrastructure inspection simulation (Legion Lab core, sim only).

A simulated inspection robot visits asset waypoints (bridge, pipeline,
tower) at a safe standoff, scores synthetic defect readings, and aborts
on unsafe wind, geofence breach, or E-stop.
"""
from __future__ import annotations
import math, random
from legion_lab import Mission, Phase, SafetyController, State, ValidationError, digest_of

MIN_STANDOFF_M = 5.0
MAX_WIND_MPS = 12.0
DEFECT_FLAG_THRESHOLD = 0.7

class Asset:
    def __init__(self, asset_id, kind, x, y, defect_signal):
        if kind not in ("bridge", "pipeline", "tower", "dam"):
            raise ValidationError(f"unknown asset kind {kind}")
        if not 0.0 <= defect_signal <= 1.0:
            raise ValidationError("defect_signal out of range")
        self.asset_id, self.kind, self.x, self.y = asset_id, kind, float(x), float(y)
        self.defect_signal = float(defect_signal)

def score_defect(signal, noise=0.0):
    """Deterministic synthetic defect score in [0,1]."""
    return round(max(0.0, min(1.0, signal + noise)), 6)

class Inspector:
    def __init__(self, robot_id="insp-00", battery_pct=95.0, geofence_radius_m=500.0):
        self.robot_id = robot_id; self.x = self.y = 0.0
        self.safety = SafetyController(speed_cap_mps=3.0)
        self.mission = Mission(self.safety, battery_pct=battery_pct)
        self.geofence_radius_m = geofence_radius_m
    def telemetry(self, tick):
        return {"schema_version": "infrastructure-inspection-telemetry/v1",
                "simulation_only": True, "robot_id": self.robot_id, "tick": tick,
                "x": round(self.x, 3), "y": round(self.y, 3),
                "battery_pct": round(self.mission.battery_pct, 3),
                "state": self.safety.state.value}

DEFAULT_ASSETS = [Asset("bridge-1", "bridge", 60, 20, 0.82),
                  Asset("pipe-1", "pipeline", 120, -40, 0.31),
                  Asset("tower-1", "tower", -80, 90, 0.55),
                  Asset("dam-1", "dam", 200, 150, 0.91)]

def run_inspection(seed=42, fault=None, assets=None, wind_mps=4.0, standoff_m=8.0):
    assets = list(assets or DEFAULT_ASSETS)
    if standoff_m < MIN_STANDOFF_M:
        raise ValidationError("standoff below minimum safe distance")
    rng = random.Random(seed)
    robot = Inspector(); robot.safety.arm(); robot.safety.start()
    robot.mission.transition(Phase.WORK)
    telemetry, findings, tick = [], [], 0
    # nearest-neighbour route, deterministic tie-break by asset_id
    remaining = sorted(assets, key=lambda a: a.asset_id)
    while remaining:
        nxt = min(remaining, key=lambda a: (math.hypot(a.x-robot.x, a.y-robot.y), a.asset_id))
        remaining.remove(nxt); tick += 1
        wind = wind_mps + (20.0 if fault == "wind" and tick == 2 else 0.0)
        if wind > MAX_WIND_MPS: robot.safety.trip("wind_limit")
        if fault == "estop" and tick == 2: robot.safety.estop()
        dist = math.hypot(nxt.x, nxt.y)
        if not robot.safety.check_pose(inside_geofence=dist <= robot.geofence_radius_m,
                                       in_no_go=False, obstacle_distance_m=standoff_m,
                                       stopping_distance_m=MIN_STANDOFF_M):
            pass
        if robot.safety.state is State.SAFE_HOLD: break
        robot.x, robot.y = nxt.x, nxt.y
        if robot.mission.drain_battery(6.0) != "ok": break
        noise = rng.uniform(-0.05, 0.05)
        score = score_defect(nxt.defect_signal, noise)
        findings.append({"asset_id": nxt.asset_id, "kind": nxt.kind,
                         "defect_score": score, "flagged": score >= DEFECT_FLAG_THRESHOLD,
                         "standoff_m": standoff_m})
        telemetry.append(robot.telemetry(tick))
    if robot.safety.state is State.SAFE_HOLD:
        report = {"project": "infrastructure-inspection", "seed": seed,
                  "status": "ABORTED_SAFETY", "simulation_only": True,
                  "findings": findings, "fault": robot.safety.fault, "inspection_result": None}
    else:
        robot.mission.transition(Phase.RETURN); robot.mission.transition(Phase.DOCKED)
        robot.safety.complete()
        report = {"project": "infrastructure-inspection", "seed": seed, "status": "COMPLETE",
                  "simulation_only": True, "findings": findings,
                  "flagged": [f["asset_id"] for f in findings if f["flagged"]],
                  "assets_inspected": len(findings)}
    report["digest"] = digest_of({**report, "telemetry": telemetry})
    return report
