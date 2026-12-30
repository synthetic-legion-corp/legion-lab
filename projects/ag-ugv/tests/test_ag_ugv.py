import unittest

from ag_ugv import (PROFILES, Field, Mission, Phase, Rect, RowFollower,
                        SafetyController, State, coverage_waypoints, profile,
                        run_mission)
from legion_lab.errors import SafetyError, ValidationError
from ag_ugv.ugvs import carrier_task, sprayer_task, weeder_task

EXPECTED = ["Legion Scout", "Legion Weeder", "Legion Seeder",
            "Legion Sampler", "Legion Sprayer", "Legion Carrier"]


class TestProfiles(unittest.TestCase):
    def test_six_named_ugvs_in_priority_order(self):
        ordered = [p.name for p in sorted(PROFILES.values(), key=lambda p: p.priority)]
        self.assertEqual(ordered, EXPECTED)

    def test_unknown_slug_refused(self):
        with self.assertRaises(ValidationError):
            profile("legion-unknown")


class TestSafety(unittest.TestCase):
    def armed(self):
        s = SafetyController(speed_cap_mps=1.0)
        s.arm(); s.start()
        return s

    def test_estop_latches_and_release_never_restarts(self):
        s = self.armed(); s.estop()
        self.assertEqual(s.state, State.SAFE_HOLD)
        self.assertFalse(s.motion_enable)
        s.release_estop()
        self.assertEqual(s.state, State.SAFE_HOLD)  # no auto-restart
        self.assertFalse(s.motion_enable)

    def test_reset_requires_ack_operator_and_safe_inputs(self):
        s = self.armed(); s.estop(); s.release_estop()
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=False, operator="op")
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=True, operator="  ")
        s.reset(acknowledged=True, operator="op")
        self.assertEqual(s.state, State.IDLE)

    def test_reset_refused_while_estop_latched(self):
        s = self.armed(); s.estop()
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=True, operator="op")

    def test_unsafe_input_trips(self):
        s = self.armed(); s.set_inputs_safe(False, "door_open")
        self.assertEqual(s.state, State.SAFE_HOLD)
        self.assertEqual(s.fault, "door_open")

    def test_speed_clamped_and_zero_when_held(self):
        s = self.armed()
        self.assertEqual(s.clamp_speed(9.0), 1.0)
        s.trip("fault")
        self.assertEqual(s.clamp_speed(0.5), 0.0)

    def test_pose_checks_trip(self):
        for kwargs, fault in [
                (dict(inside_geofence=False, in_no_go=False, obstacle_distance_m=9), "geofence_breach"),
                (dict(inside_geofence=True, in_no_go=True, obstacle_distance_m=9), "no_go_zone"),
                (dict(inside_geofence=True, in_no_go=False, obstacle_distance_m=0.2), "obstacle_stop")]:
            s = self.armed()
            self.assertFalse(s.check_pose(**kwargs))
            self.assertEqual(s.fault, fault)


class TestNavigation(unittest.TestCase):
    def test_coverage_avoids_no_go(self):
        fld = Field(no_go=(Rect(0, 0, 100, 30),))
        pts = coverage_waypoints(fld)
        self.assertTrue(pts)
        self.assertTrue(all(not fld.in_no_go(x, y) for x, y in pts))

    def test_row_loss_trips_safe_hold(self):
        s = SafetyController(); s.arm(); s.start()
        self.assertEqual(RowFollower(s).step(0.9), 0.0)
        self.assertEqual(s.state, State.SAFE_HOLD)

    def test_dropout_beyond_threshold_trips(self):
        s = SafetyController(); s.arm(); s.start()
        f = RowFollower(s, max_dropout_steps=2)
        f.step(None); f.step(None)
        self.assertNotEqual(s.state, State.SAFE_HOLD)
        f.step(None)
        self.assertEqual(s.state, State.SAFE_HOLD)

    def test_steering_corrects_toward_row(self):
        s = SafetyController(); s.arm(); s.start()
        self.assertLess(RowFollower(s).step(0.1), 0.0)


class TestMission(unittest.TestCase):
    def test_illegal_transition_refused(self):
        m = Mission(SafetyController())
        with self.assertRaises(ValidationError):
            m.transition(Phase.DOCKED)

    def test_battery_reserve_and_critical(self):
        s = SafetyController(); m = Mission(s, battery_pct=30.0)
        self.assertEqual(m.drain_battery(12.0), "return")
        self.assertEqual(m.drain_battery(10.0), "safe_hold")
        self.assertEqual(s.state, State.SAFE_HOLD)


class TestTasks(unittest.TestCase):
    def test_weeder_never_hits_crop(self):
        s = SafetyController()
        r = weeder_task(Field(), s, seed=7)
        self.assertEqual(r["crop_hits"], 0)
        self.assertEqual(r["weeded"] + r["tool_lifted_uncertain"], 30)

    def test_sprayer_never_sprays_in_buffer(self):
        fld = Field(no_go=(Rect(0, 0, 100, 60),))  # whole field buffered
        r = sprayer_task(fld, seed=7)
        self.assertEqual(r["simulated_nozzle_on"], 0)
        self.assertEqual(r["sprayed_in_buffer"], 0)
        self.assertTrue(r["simulation_only"])

    def test_carrier_refuses_over_load(self):
        self.assertTrue(carrier_task(seed=1, load_kg=900.0)["refused_over_load_limit"])


class TestFullMission(unittest.TestCase):
    def test_all_six_complete_deterministically(self):
        for slug in PROFILES:
            a, b = run_mission(slug, seed=42), run_mission(slug, seed=42)
            self.assertEqual(a["status"], "COMPLETE", slug)
            self.assertEqual(a["digest"], b["digest"], slug)
            self.assertTrue(a["simulation_only"])

    def test_fault_aborts_without_task_result(self):
        for fault in ("estop", "geofence", "obstacle"):
            r = run_mission("legion-scout", seed=1, inject_fault=fault)
            self.assertEqual(r["status"], "ABORTED_SAFETY")
            self.assertIsNone(r["task_result"])

    def test_seed_changes_digest(self):
        self.assertNotEqual(run_mission("legion-scout", seed=1)["digest"],
                            run_mission("legion-scout", seed=2)["digest"])


if __name__ == "__main__":
    unittest.main()
