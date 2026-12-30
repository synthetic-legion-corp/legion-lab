import json, pathlib, unittest
from legion_lab import ValidationError
from infrastructure_inspection import Asset, Inspector, run_inspection, score_defect
ROOT = pathlib.Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
    def test_complete_flags_high_defects(self):
        r = run_inspection(42); self.assertEqual(r["status"], "COMPLETE")
        self.assertEqual(r["assets_inspected"], 4)
        self.assertIn("bridge-1", r["flagged"]); self.assertIn("dam-1", r["flagged"])
        self.assertNotIn("pipe-1", r["flagged"])
    def test_deterministic_digest(self):
        self.assertEqual(run_inspection(42)["digest"], run_inspection(42)["digest"])
        self.assertNotEqual(run_inspection(42)["digest"], run_inspection(7)["digest"])
    def test_wind_fault_aborts_no_result(self):
        r = run_inspection(42, fault="wind")
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertIsNone(r["inspection_result"])
    def test_estop_aborts(self):
        self.assertEqual(run_inspection(42, fault="estop")["fault"], "estop")
    def test_standoff_below_minimum_refused(self):
        with self.assertRaises(ValidationError): run_inspection(standoff_m=2.0)
    def test_geofence_breach_aborts(self):
        r = run_inspection(42, assets=[Asset("far-1", "tower", 900, 0, 0.5)])
        self.assertEqual(r["status"], "ABORTED_SAFETY"); self.assertEqual(r["fault"], "geofence_breach")
    def test_asset_validation(self):
        with self.assertRaises(ValidationError): Asset("x", "castle", 0, 0, 0.5)
        with self.assertRaises(ValidationError): Asset("x", "bridge", 0, 0, 1.5)
    def test_score_clamped(self):
        self.assertEqual(score_defect(0.98, 0.2), 1.0); self.assertEqual(score_defect(0.02, -0.2), 0.0)
    def test_telemetry_shape(self):
        f = Inspector().telemetry(0)
        self.assertEqual(f["schema_version"], "infrastructure-inspection-telemetry/v1")
    def test_example_and_schemas_parse(self):
        json.loads((ROOT/"examples/inspection_mission.json").read_text())
        for s in (ROOT/"schemas").rglob("*.json"): json.loads(s.read_text())
if __name__ == "__main__": unittest.main()
