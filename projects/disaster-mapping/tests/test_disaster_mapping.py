import json, pathlib, unittest
from legion_lab import ValidationError
from disaster_mapping import MappingRobot, frontier_cells, run_mapping
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_complete_coverage_and_no_hazard_entry(self):
        r = run_mapping(42); self.assertEqual(r["status"], "COMPLETE")
        self.assertGreater(r["coverage_pct"], 50.0); self.assertFalse(r["entered_hazard"])
        self.assertTrue(r["hazards_found"])
    def test_deterministic_digest(self):
        self.assertEqual(run_mapping(42)["digest"], run_mapping(42)["digest"])
    def test_sensor_dropout_aborts_no_map_result(self):
        r = run_mapping(42, fault="sensor_dropout")
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertIsNone(r["map_result"])
    def test_estop_aborts(self):
        self.assertEqual(run_mapping(42, fault="estop")["fault"], "estop")
    def test_stale_frame_rejected(self):
        robot = MappingRobot("m", 0, 0); robot.sense(["D.."], 3)
        with self.assertRaises(ValidationError): robot.sense(["D.."], 3)
    def test_frontier_cells(self):
        self.assertIn((0,0), frontier_cells({(0,0): "D"}, ["D.."]))
        self.assertEqual(frontier_cells({(0,0): "D", (1,0): ".", (2,0): "."}, ["D.."]), [])
    def test_grid_validation(self):
        with self.assertRaises(ValidationError): run_mapping(rows=["D..", ".."])
        with self.assertRaises(ValidationError): run_mapping(rows=["...", "..."])
    def test_telemetry_shape(self):
        f = MappingRobot("m", 0, 0).sense(["D.."], 0)
        self.assertEqual(f["schema_version"], "disaster-mapping-telemetry/v1")
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/mapping_mission.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
