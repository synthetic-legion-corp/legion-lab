import unittest

from legion_lab import (Mission, Phase, SafetyController, State, digest_of)
from legion_lab.errors import SafetyError, ValidationError


class SafetyCoreTest(unittest.TestCase):
    def test_estop_latches_and_release_never_restarts(self):
        s = SafetyController()
        s.arm(); s.start()
        self.assertTrue(s.motion_enable)
        s.estop()
        self.assertIs(s.state, State.SAFE_HOLD)
        self.assertFalse(s.motion_enable)
        s.release_estop()
        self.assertIs(s.state, State.SAFE_HOLD)  # no auto-restart
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=False, operator="op")
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=True, operator="  ")
        s.reset(acknowledged=True, operator="op")
        self.assertIs(s.state, State.IDLE)

    def test_unsafe_inputs_trip_and_block_reset(self):
        s = SafetyController()
        s.arm(); s.start()
        s.set_inputs_safe(False, "door_open")
        self.assertIs(s.state, State.SAFE_HOLD)
        with self.assertRaises(SafetyError):
            s.reset(acknowledged=True, operator="op")
        s.set_inputs_safe(True)
        s.reset(acknowledged=True, operator="op")
        self.assertIs(s.state, State.IDLE)

    def test_speed_clamped_and_zero_when_not_running(self):
        s = SafetyController(speed_cap_mps=1.5)
        self.assertEqual(s.clamp_speed(3.0), 0.0)
        s.arm(); s.start()
        self.assertEqual(s.clamp_speed(3.0), 1.5)
        self.assertEqual(s.clamp_speed(-1.0), 0.0)

    def test_pose_checks_trip(self):
        for kwargs, fault in [
            (dict(inside_geofence=False, in_no_go=False, obstacle_distance_m=99.0), "geofence_breach"),
            (dict(inside_geofence=True, in_no_go=True, obstacle_distance_m=99.0), "no_go_zone"),
            (dict(inside_geofence=True, in_no_go=False, obstacle_distance_m=0.5), "obstacle_stop"),
        ]:
            s = SafetyController(); s.arm(); s.start()
            self.assertFalse(s.check_pose(**kwargs))
            self.assertEqual(s.fault, fault)


class MissionCoreTest(unittest.TestCase):
    def test_happy_path_and_illegal_transition(self):
        m = Mission(SafetyController())
        with self.assertRaises(ValidationError):
            m.transition(Phase.DOCKED)
        m.transition(Phase.WORK); m.transition(Phase.RETURN); m.transition(Phase.DOCKED)
        self.assertEqual(m.history, ["ENTER", "WORK", "RETURN", "DOCKED"])

    def test_safe_hold_forces_abort(self):
        s = SafetyController(); m = Mission(s)
        m.transition(Phase.WORK)
        s.trip("fault")
        m.transition(Phase.RETURN)
        self.assertIs(m.phase, Phase.ABORTED_SAFETY)

    def test_battery_reserve_and_critical(self):
        s = SafetyController(); m = Mission(s, battery_pct=25.0)
        self.assertEqual(m.drain_battery(6.0), "return")
        self.assertEqual(m.drain_battery(10.0), "safe_hold")
        self.assertIs(s.state, State.SAFE_HOLD)


class SimCoreTest(unittest.TestCase):
    def test_digest_deterministic_and_sensitive(self):
        self.assertEqual(digest_of({"a": 1, "b": [2]}), digest_of({"b": [2], "a": 1}))
        self.assertNotEqual(digest_of({"a": 1}), digest_of({"a": 2}))
        self.assertEqual(len(digest_of({})), 64)


if __name__ == "__main__":
    unittest.main()
