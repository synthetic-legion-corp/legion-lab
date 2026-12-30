import json, pathlib, unittest
from legion_lab import ValidationError
from civilian_drones import Drone, Waypoint, in_no_fly, run_flight
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_complete_flight_lands(self):
        r = run_flight(42); self.assertEqual(r["status"], "COMPLETE")
        self.assertTrue(r["landed"]); self.assertEqual(len(r["visited"]), 4)
    def test_deterministic_digest(self):
        self.assertEqual(run_flight(42)["digest"], run_flight(42)["digest"])
    def test_altitude_cap_refused(self):
        with self.assertRaises(ValidationError):
            run_flight(waypoints=[Waypoint("hi", 10, 10, 200)])
    def test_no_fly_waypoint_refused(self):
        with self.assertRaises(ValidationError):
            run_flight(waypoints=[Waypoint("nf", 300, 300, 60)])
    def test_purpose_allowlist(self):
        with self.assertRaises(ValidationError): run_flight(purpose="racing")
        self.assertEqual(run_flight(purpose="agriculture_scouting")["status"], "COMPLETE")
    def test_wind_fault_aborts(self):
        r = run_flight(42, fault="wind")
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertIsNone(r["flight_result"])
    def test_lost_link_returns_home(self):
        r = run_flight(42, fault="lost_link")
        self.assertEqual(r["status"], "RETURNED_HOME"); self.assertEqual(r["rth_reason"], "lost_link")
        self.assertTrue(r["landed"])
    def test_estop_aborts(self):
        self.assertEqual(run_flight(42, fault="estop")["fault"], "estop")
    def test_in_no_fly(self):
        self.assertTrue(in_no_fly(300, 300, [(300.0,300.0,80.0)]))
        self.assertFalse(in_no_fly(0, 0, [(300.0,300.0,80.0)]))
    def test_telemetry_and_files(self):
        self.assertEqual(Drone().telemetry(0)["schema_version"], "civilian-drones-telemetry/v1")
        json.loads((ROOT/"examples/flight_mission.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
