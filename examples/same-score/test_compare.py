"""Offline CLI controls. Run with python3 -B -m unittest discover -v."""

from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"


def row(**changes):
    return dict(dict(sample="s", epoch=1, scorer="mc", instance="v1",
                     grade=1, choice="A"), **changes)


def run_cli(*args):
    return subprocess.run([sys.executable, "-IB", str(ROOT / "compare.py"), *args],
                          capture_output=True, text=True, timeout=6)


class Comparison(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def write(self, name, rows):
        path = self.folder / name
        with path.open("wb") as f:
            for entry in rows:
                data = entry if isinstance(entry, bytes) else json.dumps(entry).encode()
                f.write(data + b"\n")
        return path

    def check_report(self, live, new, decision):
        result = run_cli("--json", live, new)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.returncode, {"MATCH": 0, "REVIEW": 1, "HOLD": 2}[decision])
        report = json.loads(result.stdout)
        self.assertEqual(report["decision"], decision)
        overall = report["overall"]
        for t in [overall, *report["by_scorer"]]:
            self.assertEqual(t["keys"], t["paired"] + t["excluded"])
            self.assertEqual(t["paired"], t["same"] + t["both"] + t["grade_only"] + t["choice_only"])
            self.assertEqual(t["grade_flips"], t["gains"] + t["losses"])
            self.assertEqual(t["grade_flips"], t["grade_only"] + t["both"])
            self.assertEqual(t["choice_changes"], t["choice_only"] + t["both"])
            self.assertEqual(t["rescored"]["paired_correct"] - t["live"]["paired_correct"],
                             t["gains"] - t["losses"])
            for side in ("live", "rescored"):
                s = t[side]
                self.assertEqual(s["keys"] + s["missing"], t["keys"])
                self.assertEqual(s["keys"], s["usable"] + s["invalid"] + s["ambiguous"])
        self.assertEqual(len(report["cases"]), overall["keys"] - overall["same"])
        for field, count in overall.items():
            if isinstance(count, int):
                self.assertEqual(count, sum(g[field] for g in report["by_scorer"]))
        return report

    def compare(self, live, new, decision):
        return self.check_report(self.write("left", live), self.write("right", new), decision)

    def test_balanced_swap_and_same_grade_choice_drift(self):
        r = self.check_report(EXAMPLES / "live.jsonl", EXAMPLES / "rescored.jsonl", "REVIEW")
        t = r["overall"]
        self.assertEqual((t["paired"], t["live"]["paired_correct"], t["rescored"]["paired_correct"]),
                         (6, 3, 3))
        self.assertEqual((t["gains"], t["losses"], t["choice_changes"]), (1, 1, 2))
        self.assertEqual([(c["sample"], c["instance"], c["kind"]) for c in r["cases"]],
                         [("q01", "strict", "both"), ("q02", "lenient", "choice_only"),
                          ("q02", "strict", "grade_only")])
        self.assertEqual([(g["instance"], g["grade_flips"]) for g in r["by_scorer"]],
                         [("lenient", 0), ("strict", 2)])

    def test_choice_alone_blocks_match(self):
        r = self.compare([row()], [row(choice="a")], "REVIEW")
        self.assertEqual(r["overall"]["grade_flips"], 0)
        self.assertEqual(r["overall"]["choice_only"], 1)

    def test_reordered_distinct_instances_and_epochs_match(self):
        rows = [row(), row(instance="v2", grade=0), row(scorer="other"),
                row(epoch=2, grade=0, choice="C"), row(sample="S")]
        r = self.compare(rows, reversed(rows), "MATCH")
        self.assertEqual(r["overall"]["same"], 5)
        self.assertEqual(len(r["by_scorer"]), 3)

    def test_each_key_component_is_required_for_pairing(self):
        right = [row(sample="t"), row(epoch=2), row(scorer="new"), row(instance="v2")]
        r = self.compare([row(grade=0)], right, "HOLD")
        t = r["overall"]
        self.assertEqual((t["keys"], t["paired"], t["grade_flips"]), (5, 0, 0))
        self.assertEqual((t["live"]["missing"], t["rescored"]["missing"]), (4, 1))

    def test_incomplete_export_retains_only_real_flip(self):
        r = self.check_report(EXAMPLES / "live.jsonl", EXAMPLES / "incomplete.jsonl", "HOLD")
        t = r["overall"]
        self.assertEqual((t["keys"], t["paired"], t["excluded"], t["grade_flips"]), (7, 2, 5, 1))
        self.assertEqual(r["inputs"]["rescored"], dict(rows=7, invalid_rows=2, unkeyed_rows=1))
        self.assertEqual(r["unkeyed"]["rescored"], [dict(line=6, errors=["missing instance"])])
        self.assertEqual(t["rescored"], dict(keys=5, ambiguous=1, invalid=1, missing=2,
                                             usable=3, paired_correct=1))

    def test_all_side_state_combinations(self):
        # Include exact duplicates and a valid row colliding with an invalid one.
        variants = {"missing": [], "usable": [1], "invalid": [False],
                    "identical": [1, 1], "mixed": [1, None], "conflict": [0, 1]}
        def status(name):
            return "ambiguous" if len(variants[name]) > 1 else name

        live, new, expected = [], [], {}
        for a, b in product(variants, repeat=2):
            if a == b == "missing":
                continue
            key = a + "-" + b
            live.extend(row(sample=key, grade=v) for v in variants[a])
            new.extend(row(sample=key, grade=0 if v == 1 else v) for v in variants[b])
            expected[key] = (status(a), status(b))

        r = self.compare(live, new, "HOLD")
        self.assertEqual(r["overall"]["paired"], 1)
        self.assertEqual(r["overall"]["losses"], 1)
        self.assertEqual({c["sample"]: (c["live"]["state"], c["rescored"]["state"])
                          for c in r["cases"]}, expected)
        for side, rows in (("live", live), ("rescored", new)):
            lines = [v["line"] for c in r["cases"] for v in c[side]["rows"]]
            self.assertEqual(sorted(lines), list(range(1, len(rows) + 1)))

    def test_invalid_payload_never_creates_flip(self):
        bad = [row(grade=x) for x in (True, "0", -1, 2, 0.0, float("nan"), None)]
        bad += [row(choice=x) for x in ("", " B", [], None, 3)]
        bad += [row(extra="do not echo"), row(), row()]
        del bad[-1]["choice"]
        del bad[-2]["grade"]
        for index, entry in enumerate(bad):
            entry["sample"] = str(index)
        r = self.compare([row(sample=x["sample"], grade=0) for x in bad], bad, "HOLD")
        self.assertEqual(r["overall"]["rescored"]["invalid"], len(bad))
        self.assertEqual(r["overall"]["paired"], 0)
        self.assertNotIn("do not echo", json.dumps(r))

    def test_unkeyed_lines_block_otherwise_clean_match(self):
        bad = [b"", b"{", b"\xff", [], None, row(epoch=True), row(epoch=1.0),
               row(epoch=0), row(scorer={}), row(instance=" "), row(sample=1)]
        r = self.compare([*bad, row()], [row()], "HOLD")
        self.assertEqual(r["overall"]["same"], 1)
        self.assertEqual([u["line"] for u in r["unkeyed"]["live"]], list(range(1, len(bad) + 1)))

    def test_repeated_fields_and_invalid_duplicate_quarantined(self):
        raw = json.dumps(row()).encode()[:-1]
        r = self.compare([row(grade=0)], [row(), raw + b', "grade":1}', raw + b', "epoch":2}'], "HOLD")
        c = r["cases"][0]
        self.assertEqual(c["rescored"]["state"], "ambiguous")
        self.assertEqual(c["rescored"]["rows"][1]["errors"], ["duplicate grade"])
        self.assertEqual(r["unkeyed"]["rescored"][0]["errors"], ["duplicate epoch"])
        self.assertEqual(r["overall"]["grade_flips"], 0)

    def test_no_pairs_or_empty_exports_never_match(self):
        self.compare([], [], "HOLD")
        self.compare([], [row()], "HOLD")
        result = run_cli(self.write("a", [row()]), self.write("b", []))
        self.assertEqual(result.returncode, 2)
        self.assertIn("n/a (0 paired)", result.stdout)
        self.assertNotIn("%", result.stdout)

    def test_unreadable_input_is_a_file_error(self):
        result = run_cli(self.folder / "absent", self.write("b", []))
        self.assertEqual(result.returncode, 3)
        self.assertIn("Cannot read export", result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
