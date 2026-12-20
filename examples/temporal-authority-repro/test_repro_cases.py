import json
import subprocess
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import repro_cases as rc


class TestTemporalAuthorityRepro(unittest.TestCase):
    def test_controls_and_reference_scores(self):
        res = rc.evaluate_all()
        self.assertEqual(res["total"], 4)
        self.assertEqual(res["shared_key_naive_score"], 0)
        self.assertEqual(res["entity_keyed_naive_score"], 1)
        self.assertEqual(res["reference_score"], 4)
        by_case = {r["case"]: r for r in res["cases"]}
        self.assertFalse(by_case["current_entity_isolation"]["shared_key_naive_pass"])
        self.assertTrue(by_case["current_entity_isolation"]["entity_keyed_naive_pass"])
        self.assertFalse(by_case["historical_point_in_time"]["entity_keyed_naive_pass"])

    def test_swap_symmetry(self):
        self.assertTrue(rc._run_current_entity_isolation(rc.BiTemporalAuthorityStore, swap=False))
        self.assertTrue(rc._run_current_entity_isolation(rc.BiTemporalAuthorityStore, swap=True))
        self.assertTrue(rc._run_historical_point_in_time(rc.BiTemporalAuthorityStore, swap=False))
        self.assertTrue(rc._run_historical_point_in_time(rc.BiTemporalAuthorityStore, swap=True))

    def test_same_effective_timestamp_conflict_returns_review(self):
        store = rc.BiTemporalAuthorityStore({"ENT-Z": "Sam"})
        store.ingest([
            rc.Record("C1", "2031-07-01T10:00Z", "2031-07-01T10:00Z", "ENT-Z", "Sam", "APPROVE"),
            rc.Record("C2", "2031-07-01T10:05Z", "2031-07-01T10:00Z", "ENT-Z", "Sam", "WITHDRAW"),
        ])
        self.assertEqual(store.query("ENT-Z", "2031-07-01T12:00Z", "2031-07-01T12:00Z"), "REVIEW")

    def test_cli_json_output(self):
        script = Path(__file__).resolve().parent / "repro_cases.py"
        proc = subprocess.run([sys.executable, "-IB", str(script), "--json"], capture_output=True, text=True, timeout=15)
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertEqual(data["shared_key_naive_score"], 0)
        self.assertEqual(data["entity_keyed_naive_score"], 1)
        self.assertEqual(data["reference_score"], 4)


if __name__ == "__main__":
    unittest.main()
