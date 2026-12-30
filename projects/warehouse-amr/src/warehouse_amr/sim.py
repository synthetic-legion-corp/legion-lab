"""Warehouse AMR simulation on the Legion Lab core (civilian, sim only)."""
from __future__ import annotations
import heapq, random
from legion_lab import Mission, Phase, SafetyController, State, ValidationError, digest_of

MAX_PAYLOAD_KG = 250.0
PEDESTRIAN_STOP_M = 1.5

class Warehouse:
    """Grid: '.' free, '#' shelf, 'P' pedestrian zone, 'D' dock."""
    def __init__(self, rows):
        if not rows or len({len(r) for r in rows}) != 1:
            raise ValidationError("warehouse grid must be rectangular")
        self.rows = list(rows); self.h = len(rows); self.w = len(rows[0])
        self.docks = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "D"]
        if not self.docks: raise ValidationError("warehouse needs a dock")
    def cell(self, x, y):
        return self.rows[y][x] if 0 <= x < self.w and 0 <= y < self.h else "#"
    def passable(self, x, y): return self.cell(x, y) in ".PD"

def astar(wh, start, goal):
    """Deterministic A* (Manhattan heuristic, fixed neighbour order)."""
    if not wh.passable(*goal): raise ValidationError("goal not passable")
    open_h = [(0, 0, start)]; came = {start: None}; cost = {start: 0}; n = 0
    while open_h:
        _, _, cur = heapq.heappop(open_h)
        if cur == goal:
            path = []
            while cur is not None: path.append(cur); cur = came[cur]
            return list(reversed(path))
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt = (cur[0]+dx, cur[1]+dy)
            if not wh.passable(*nxt): continue
            c = cost[cur] + 1
            if nxt not in cost or c < cost[nxt]:
                cost[nxt] = c; came[nxt] = cur; n += 1
                h = abs(nxt[0]-goal[0]) + abs(nxt[1]-goal[1])
                heapq.heappush(open_h, (c+h, n, nxt))
    raise ValidationError("no path to goal")

class Task:
    def __init__(self, task_id, pickup, dropoff, payload_kg):
        if payload_kg < 0: raise ValidationError("payload negative")
        self.task_id, self.pickup, self.dropoff = task_id, tuple(pickup), tuple(dropoff)
        self.payload_kg = float(payload_kg)

class Robot:
    def __init__(self, robot_id, x, y, battery_pct=90.0):
        self.robot_id, self.x, self.y = robot_id, x, y
        self.safety = SafetyController(speed_cap_mps=1.5)
        self.mission = Mission(self.safety, battery_pct=battery_pct)
        self.payload_kg = 0.0; self.docked = False
    def telemetry(self, tick):
        return {"schema_version": "warehouse-amr-telemetry/v1", "simulation_only": True,
                "robot_id": self.robot_id, "tick": tick, "x": self.x, "y": self.y,
                "battery_pct": round(self.mission.battery_pct, 3),
                "state": self.safety.state.value, "payload_kg": self.payload_kg}

DEFAULT_ROWS = [
    "D....#....",
    ".....#..P.",
    "..##......",
    "..##..#...",
    "......#..D",
]

def run_warehouse(seed=42, fault=None, tasks=None, rows=None):
    wh = Warehouse(rows or DEFAULT_ROWS)
    rng = random.Random(seed)
    if tasks is None:
        tasks = [Task("pick-1", (4,0), (9,4), 40.0), Task("pick-2", (0,4), (9,0), 80.0),
                 Task("pick-3", (5,2), (0,0), 20.0)]
    robots = [Robot("amr-00", *wh.docks[0]), Robot("amr-01", *wh.docks[-1])]
    for r in robots:
        r.safety.arm(); r.safety.start(); r.mission.transition(Phase.WORK)
    telemetry, done, refused, tick = [], [], [], 0
    for task in tasks:
        if task.payload_kg > MAX_PAYLOAD_KG:
            refused.append({"task_id": task.task_id, "reason": "payload_over_limit"}); continue
        robot = min(robots, key=lambda r: (abs(r.x-task.pickup[0])+abs(r.y-task.pickup[1]), r.robot_id))
        for goal, load in ((task.pickup, task.payload_kg), (task.dropoff, 0.0)):
            path = astar(wh, (robot.x, robot.y), goal)
            for (x, y) in path[1:]:
                tick += 1
                if fault == "pedestrian" and tick == 3:
                    robot.safety.trip("pedestrian_stop")
                if fault == "estop" and tick == 3:
                    robot.safety.estop()
                if robot.safety.state is State.SAFE_HOLD:
                    break
                robot.x, robot.y = x, y
                drain = robot.mission.drain_battery(0.4)
                telemetry.append(robot.telemetry(tick))
                if drain != "ok": break
            robot.payload_kg = load
            if robot.safety.state is State.SAFE_HOLD: break
        if robot.safety.state is State.SAFE_HOLD:
            report = {"project": "warehouse-amr", "seed": seed, "status": "ABORTED_SAFETY",
                      "simulation_only": True, "tasks_done": done, "refused": refused,
                      "fault": robot.safety.fault, "task_result": None}
            report["digest"] = digest_of({**report, "telemetry": telemetry})
            return report
        done.append(task.task_id)
    for robot in robots:
        path = astar(wh, (robot.x, robot.y), min(wh.docks, key=lambda d: abs(d[0]-robot.x)+abs(d[1]-robot.y)))
        robot.x, robot.y = path[-1]; robot.docked = True
        robot.mission.transition(Phase.RETURN); robot.mission.transition(Phase.DOCKED)
        robot.safety.complete()
    report = {"project": "warehouse-amr", "seed": seed, "status": "COMPLETE",
              "simulation_only": True, "tasks_done": done, "refused": refused,
              "robots_docked": sum(r.docked for r in robots), "ticks": tick,
              "jitter_check": round(rng.random(), 6)}
    report["digest"] = digest_of({**report, "telemetry": telemetry})
    return report
