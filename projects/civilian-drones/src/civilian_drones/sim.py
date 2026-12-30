"""Civilian drone simulation (Legion Lab core, sim only).

Mapping / inspection / agriculture-scouting flights in simulation:
altitude cap, geofence, no-fly zones, wind limit, battery
return-to-home, and lost-link return-to-home. Camera payload only.
"""
from __future__ import annotations
import math, random
from legion_lab import Mission, Phase, SafetyController, State, ValidationError, digest_of

MAX_ALTITUDE_M = 120.0
MAX_WIND_MPS = 10.0
ALLOWED_PURPOSES = ("mapping", "inspection", "agriculture_scouting")

class Waypoint:
    def __init__(self, wp_id, x, y, altitude_m):
        if altitude_m <= 0: raise ValidationError("altitude must be positive")
        self.wp_id, self.x, self.y, self.altitude_m = wp_id, float(x), float(y), float(altitude_m)

def in_no_fly(x, y, zones):
    return any(math.hypot(x-zx, y-zy) <= r for zx, zy, r in zones)

class Drone:
    def __init__(self, drone_id="drone-00", battery_pct=95.0, geofence_radius_m=1000.0):
        self.drone_id = drone_id; self.x = self.y = 0.0; self.altitude_m = 0.0
        self.safety = SafetyController(speed_cap_mps=15.0)
        self.mission = Mission(self.safety, battery_pct=battery_pct)
        self.geofence_radius_m = geofence_radius_m; self.landed = True
    def telemetry(self, tick):
        return {"schema_version": "civilian-drones-telemetry/v1", "simulation_only": True,
                "drone_id": self.drone_id, "tick": tick, "x": round(self.x, 3),
                "y": round(self.y, 3), "altitude_m": self.altitude_m,
                "battery_pct": round(self.mission.battery_pct, 3),
                "state": self.safety.state.value}

DEFAULT_WAYPOINTS = [Waypoint("wp-1", 100, 50, 60), Waypoint("wp-2", 200, 120, 80),
                     Waypoint("wp-3", 150, 220, 60), Waypoint("wp-4", 40, 160, 50)]
DEFAULT_NO_FLY = [(300.0, 300.0, 80.0)]  # synthetic protected zone

def run_flight(seed=42, fault=None, waypoints=None, purpose="mapping",
               wind_mps=3.0, no_fly_zones=None):
    if purpose not in ALLOWED_PURPOSES:
        raise ValidationError(f"purpose must be one of {ALLOWED_PURPOSES}")
    waypoints = list(waypoints or DEFAULT_WAYPOINTS)
    zones = list(no_fly_zones if no_fly_zones is not None else DEFAULT_NO_FLY)
    for wp in waypoints:
        if wp.altitude_m > MAX_ALTITUDE_M:
            raise ValidationError(f"{wp.wp_id} above altitude cap")
        if in_no_fly(wp.x, wp.y, zones):
            raise ValidationError(f"{wp.wp_id} inside no-fly zone")
    rng = random.Random(seed)
    drone = Drone(); drone.safety.arm(); drone.safety.start()
    drone.mission.transition(Phase.WORK); drone.landed = False
    telemetry, visited, tick, rth_reason = [], [], 0, None
    for wp in waypoints:
        tick += 1
        wind = wind_mps + (15.0 if fault == "wind" and tick == 2 else 0.0)
        if wind > MAX_WIND_MPS: drone.safety.trip("wind_limit")
        if fault == "estop" and tick == 2: drone.safety.estop()
        dist = math.hypot(wp.x, wp.y)
        drone.safety.check_pose(inside_geofence=dist <= drone.geofence_radius_m,
                                in_no_go=in_no_fly(wp.x, wp.y, zones),
                                obstacle_distance_m=50.0)
        if drone.safety.state is State.SAFE_HOLD: break
        if fault == "lost_link" and tick == 2:
            rth_reason = "lost_link"; break
        drone.x, drone.y, drone.altitude_m = wp.x, wp.y, wp.altitude_m
        drain = drone.mission.drain_battery(12.0)
        visited.append(wp.wp_id); telemetry.append(drone.telemetry(tick))
        if drain == "return": rth_reason = "battery_reserve"; break
        if drain == "safe_hold": break
    if drone.safety.state is State.SAFE_HOLD:
        report = {"project": "civilian-drones", "seed": seed, "status": "ABORTED_SAFETY",
                  "simulation_only": True, "purpose": purpose, "visited": visited,
                  "fault": drone.safety.fault, "flight_result": None, "landed": False}
    else:
        drone.x = drone.y = drone.altitude_m = 0.0; drone.landed = True
        drone.mission.transition(Phase.RETURN); drone.mission.transition(Phase.DOCKED)
        drone.safety.complete()
        report = {"project": "civilian-drones", "seed": seed,
                  "status": "RETURNED_HOME" if rth_reason else "COMPLETE",
                  "simulation_only": True, "purpose": purpose, "visited": visited,
                  "rth_reason": rth_reason, "landed": True,
                  "jitter_check": round(rng.random(), 6)}
    report["digest"] = digest_of({**report, "telemetry": telemetry})
    return report
