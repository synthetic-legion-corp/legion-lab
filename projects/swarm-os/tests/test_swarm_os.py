import json
import pathlib
import unittest

from legion_lab import Phase, SafetyError, State, ValidationError
from swarm_os import Mesh, Node, Task, allocate, make_nodes, run_swarm

ROOT = pathlib.Path(__file__).resolve().parents[1]


def armed(node_id="node-00", x=5.0, y=5.0, battery=90.0):
    node = Node(node_id, x, y, battery_pct=battery)
    node.safety.arm()
    node.safety.start()
    node.mission.transition(Phase.WORK)
    return node


class TestNode(unittest.TestCase):
    def test_telemetry_frame_shape(self):
        frame = armed().telemetry(0)
        self.assertEqual(frame["schema_version"], "swarm-node-telemetry/v1")
        self.assertTrue(frame["simulation_only"])
        self.assertEqual(frame["link_status"], "connected")

    def test_out_of_order_telemetry_rejected(self):
        node = armed()
        node.telemetry(3)
        with self.assertRaises(ValidationError):
            node.telemetry(3)

    def test_return_to_dock(self):
        node = armed(x=30.0, y=40.0)
        self.assertTrue(node.return_to_dock())
        self.assertTrue(node.docked)
        self.assertEqual(node.mission.phase, Phase.DOCKED)

    def test_battery_critical_trips_safe_hold(self):
        node = armed(x=90.0, y=90.0, battery=11.0)
        self.assertFalse(node.return_to_dock())
        self.assertEqual(node.safety.state, State.SAFE_HOLD)

    def test_estop_latches_and_reset_needs_acknowledgement(self):
        node = armed()
        node.safety.estop()
        self.assertFalse(node.safety.motion_enable)
        node.safety.release_estop()  # never auto-restarts
        self.assertEqual(node.safety.state, State.SAFE_HOLD)
        with self.assertRaises(SafetyError):
            node.safety.reset(acknowledged=False, operator="op-1")
        node.safety.reset(acknowledged=True, operator="op-1")
        self.assertEqual(node.safety.state, State.IDLE)


class TestMesh(unittest.TestCase):
    def test_partition_quarantines_unreachable_node(self):
        nodes = [armed("node-00", 0, 0), armed("node-01", 10, 0),
                 armed("node-02", 500, 500)]
        mesh = Mesh(nodes, radio_range_m=60.0)
        self.assertEqual(mesh.refresh_quarantine(), ["node-02"])
        self.assertFalse(nodes[2].eligible_for_task())

    def test_heal_clears_quarantine_not_safe_hold(self):
        nodes = [armed("node-00", 0, 0), armed("node-01", 10, 0)]
        mesh = Mesh(nodes, radio_range_m=60.0)
        mesh.cut("node-00", "node-01")
        self.assertEqual(mesh.refresh_quarantine(), ["node-01"])
        nodes[1].safety.estop()
        mesh.heal_all()
        self.assertEqual(mesh.refresh_quarantine(), [])
        self.assertEqual(nodes[1].safety.state, State.SAFE_HOLD)

    def test_duplicate_node_id_rejected(self):
        with self.assertRaises(ValidationError):
            Mesh([armed("node-00"), armed("node-00")])


class TestAllocation(unittest.TestCase):
    def test_nearest_eligible_wins_deterministically(self):
        nodes = [armed("node-00", 0, 0), armed("node-01", 50, 0)]
        result = allocate([Task("t-1", 48.0, 0.0)], nodes)
        self.assertEqual(result["assignments"], {"t-1": "node-01"})

    def test_quarantined_and_low_battery_refused(self):
        q = armed("node-00", 0, 0)
        q.quarantined = True
        low = armed("node-01", 1, 0, battery=15.0)
        result = allocate([Task("t-1", 0.0, 0.0)], [q, low])
        self.assertEqual(result["unassigned"], ["t-1"])

    def test_one_task_per_node(self):
        nodes = [armed("node-00", 0, 0)]
        result = allocate([Task("t-1", 1, 0), Task("t-2", 2, 0)], nodes)
        self.assertEqual(result["unassigned"], ["t-2"])


class TestSwarmSim(unittest.TestCase):
    def test_complete_mission_all_docked(self):
        report = run_swarm(seed=42)
        self.assertEqual(report["status"], "COMPLETE")
        self.assertEqual(len(report["completed_tasks"]), 4)
        self.assertEqual(len(report["docked"]), 6)
        self.assertTrue(report["simulation_only"])

    def test_deterministic_replay_digest(self):
        self.assertEqual(run_swarm(seed=42)["digest"],
                         run_swarm(seed=42)["digest"])
        self.assertNotEqual(run_swarm(seed=42)["digest"],
                            run_swarm(seed=7)["digest"])

    def test_partition_node_quarantined_no_task_returns_dock(self):
        report = run_swarm(seed=42, inject_fault="partition")
        self.assertEqual(report["status"], "COMPLETE_WITH_QUARANTINE")
        self.assertEqual(report["quarantined"], ["node-05"])
        self.assertNotIn("node-05", report["assignments"].values())
        self.assertIn("node-05", report["docked"])

    def test_estop_aborts_with_no_task_result(self):
        report = run_swarm(seed=42, inject_fault="estop")
        self.assertEqual(report["status"], "ABORTED_SAFETY")
        self.assertIsNone(report["task_result"])

    def test_example_and_schemas_parse(self):
        example = json.loads((ROOT / "examples/swarm_mission.json").read_text())
        self.assertTrue(example["simulation_only"])
        for schema in (ROOT / "schemas").rglob("*.json"):
            json.loads(schema.read_text())

    def test_make_nodes_deterministic(self):
        a = [(n.node_id, n.x, n.y) for n in make_nodes(42, 3)]
        b = [(n.node_id, n.x, n.y) for n in make_nodes(42, 3)]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
