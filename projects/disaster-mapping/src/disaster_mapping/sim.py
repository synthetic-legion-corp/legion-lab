"""Civilian disaster-area mapping simulation (Legion Lab core, sim only).

A ground robot maps a synthetic affected area for civilian responders:
it explores frontiers, never enters hazard cells, and holds position
on stale sensor data instead of guessing.
"""
from __future__ import annotations
import random
from legion_lab import Mission, Phase, SafetyController, State, ValidationError, digest_of

# '.' free, '#' blocked rubble, 'H' hazard (never enter), 'D' base/dock
DEFAULT_ROWS = [
    "D....#....",
    ".##..#..H.",
    ".....##...",
    ".H...#..#.",
    "....#.....",
]
SENSOR_RADIUS = 1

def frontier_cells(known, rows):
    """Known-free cells adjacent to unknown cells, sorted deterministically.
    `known` maps cell -> sensed character."""
    out = []
    for (x, y) in sorted(c for c, v in known.items() if v in ".D"):
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if n not in known and 0 <= n[1] < len(rows) and 0 <= n[0] < len(rows[0]):
                out.append((x, y)); break
    return out

class MappingRobot:
    def __init__(self, robot_id, x, y, battery_pct=95.0):
        self.robot_id, self.x, self.y = robot_id, x, y
        self.safety = SafetyController(speed_cap_mps=1.0)
        self.mission = Mission(self.safety, battery_pct=battery_pct)
        self.known = {}; self.last_frame_tick = -1
    def sense(self, rows, tick):
        if tick <= self.last_frame_tick:
            raise ValidationError("stale/out-of-order sensor frame rejected")
        self.last_frame_tick = tick
        for dy in range(-SENSOR_RADIUS, SENSOR_RADIUS+1):
            for dx in range(-SENSOR_RADIUS, SENSOR_RADIUS+1):
                x, y = self.x+dx, self.y+dy
                if 0 <= y < len(rows) and 0 <= x < len(rows[0]):
                    self.known[(x, y)] = rows[y][x]
        return {"schema_version": "disaster-mapping-telemetry/v1", "simulation_only": True,
                "robot_id": self.robot_id, "tick": tick, "x": self.x, "y": self.y,
                "known_cells": len(self.known), "state": self.safety.state.value}
    def passable_known(self, x, y):
        return self.known.get((x, y)) in (".", "D")

def _bfs(robot, goal):
    from collections import deque
    q = deque([(robot.x, robot.y)]); came = {(robot.x, robot.y): None}
    while q:
        cur = q.popleft()
        if cur == goal:
            path = []
            while cur is not None: path.append(cur); cur = came[cur]
            return list(reversed(path))
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (cur[0]+dx, cur[1]+dy)
            if n not in came and robot.passable_known(*n):
                came[n] = cur; q.append(n)
    return None

def run_mapping(seed=42, fault=None, rows=None, max_steps=400):
    rows = list(rows or DEFAULT_ROWS)
    if len({len(r) for r in rows}) != 1: raise ValidationError("grid must be rectangular")
    base = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "D"]
    if not base: raise ValidationError("grid needs a base cell D")
    rng = random.Random(seed)
    robot = MappingRobot("mapper-00", *base[0])
    robot.safety.arm(); robot.safety.start(); robot.mission.transition(Phase.WORK)
    telemetry = [robot.sense(rows, 0)]; tick = 0; entered_hazard = False
    while tick < max_steps:
        frontiers = frontier_cells(robot.known, rows)
        targets = []
        for f in frontiers:
            path = _bfs(robot, f)
            if path and len(path) > 1: targets.append((len(path), f, path))
        if not targets: break
        targets.sort(key=lambda t: (t[0], t[1]))
        for (x, y) in targets[0][2][1:]:
            tick += 1
            if fault == "sensor_dropout" and tick == 4:
                robot.safety.trip("sensor_dropout_stale_data")
            if fault == "estop" and tick == 4:
                robot.safety.estop()
            if robot.safety.state is State.SAFE_HOLD: break
            if rows[y][x] == "H": entered_hazard = True; robot.safety.trip("hazard_entry")
            robot.x, robot.y = x, y
            if robot.mission.drain_battery(0.3) != "ok": break
            telemetry.append(robot.sense(rows, tick))
        if robot.safety.state is State.SAFE_HOLD: break
        if robot.mission.battery_pct <= 20.0: break
    total = len(rows) * len(rows[0])
    coverage = round(100.0 * len(robot.known) / total, 2)
    hazards = sorted([list(c) for c, v in robot.known.items() if v == "H"])
    if robot.safety.state is State.SAFE_HOLD:
        report = {"project": "disaster-mapping", "seed": seed, "status": "ABORTED_SAFETY",
                  "simulation_only": True, "coverage_pct": coverage, "hazards_found": hazards,
                  "entered_hazard": entered_hazard, "fault": robot.safety.fault, "map_result": None}
    else:
        report = {"project": "disaster-mapping", "seed": seed, "status": "COMPLETE",
                  "simulation_only": True, "coverage_pct": coverage, "hazards_found": hazards,
                  "entered_hazard": entered_hazard, "ticks": tick,
                  "jitter_check": round(rng.random(), 6)}
    report["digest"] = digest_of({**report, "telemetry": telemetry,
                                  "known": sorted([list(k)+[v] for k, v in robot.known.items()])})
    return report
