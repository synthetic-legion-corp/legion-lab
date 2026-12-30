import json, pathlib, unittest
from legion_lab import State, ValidationError
from warehouse_amr import Robot, Task, Warehouse, astar, run_warehouse
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_complete_and_docked(self):
        r = run_warehouse(42); self.assertEqual(r["status"], "COMPLETE")
        self.assertEqual(r["robots_docked"], 2); self.assertEqual(len(r["tasks_done"]), 3)
    def test_deterministic_digest(self):
        self.assertEqual(run_warehouse(42)["digest"], run_warehouse(42)["digest"])
        self.assertNotEqual(run_warehouse(42)["digest"], run_warehouse(7)["digest"])
    def test_payload_over_limit_refused(self):
        r = run_warehouse(42, tasks=[Task("heavy", (4,0), (9,4), 999.0)])
        self.assertEqual(r["refused"][0]["reason"], "payload_over_limit"); self.assertEqual(r["tasks_done"], [])
    def test_pedestrian_fault_aborts_no_result(self):
        r = run_warehouse(42, fault="pedestrian")
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertIsNone(r["task_result"])
    def test_estop_fault_aborts(self):
        self.assertEqual(run_warehouse(42, fault="estop")["fault"], "estop")
    def test_astar_avoids_shelves(self):
        wh = Warehouse(["D.#..", "..#..", "....."])
        path = astar(wh, (0,0), (4,0))
        self.assertTrue(all(wh.cell(x,y) != "#" for x,y in path))
    def test_astar_unreachable_raises(self):
        wh = Warehouse(["D#.", "##.", "..."])
        with self.assertRaises(ValidationError): astar(wh, (0,0), (2,0))
    def test_grid_validation(self):
        with self.assertRaises(ValidationError): Warehouse(["D..", ".."])
        with self.assertRaises(ValidationError): Warehouse(["...", "..."])
    def test_telemetry_shape(self):
        f = Robot("amr-00", 0, 0).telemetry(0)
        self.assertEqual(f["schema_version"], "warehouse-amr-telemetry/v1"); self.assertTrue(f["simulation_only"])
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/warehouse_mission.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
