import csv
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import CORPUS, FIXTURES, HARNESS, run  # noqa: E402

SCRIPT = os.path.join(HARNESS, "claims_vs_verdicts.py")
CSVS = ["verdict_rows.csv", "family_table.csv", "claims.csv", "installs.csv", "time_cost.csv", "month_table.csv"]


def _run_on(*paths):
    out_dir = tempfile.mkdtemp(prefix="cvv-")
    rc, out, err = run(SCRIPT, "--registry", *paths, "--out", out_dir)
    return rc, out, err, out_dir


def test_runs_on_bundled_slice_and_showpieces():
    rc, out, err, out_dir = _run_on(os.path.join(CORPUS, "slice_7117_7203.jsonl"), os.path.join(CORPUS, "showpieces.jsonl"))
    try:
        assert rc == 0, (rc, out, err)
        assert "rows 97" in out, out
        for name in CSVS:
            p = os.path.join(out_dir, name)
            assert os.path.isfile(p), name
            rows = list(csv.DictReader(open(p)))
            assert rows is not None
        assert os.path.isfile(os.path.join(out_dir, "g03_summary.txt"))
        # the showpieces hold known verdict-shaped rows: 3326 (retracted review), 15127-15129 (reviewed / installed)
        vr = {r["seq"]: r for r in csv.DictReader(open(os.path.join(out_dir, "verdict_rows.csv")))}
        assert "3326" in vr, sorted(vr)[:10]
        assert vr["3326"]["outcome"] in ("NONPASS", "PASS", "VOID")
        assert "CLAIM regex:" in out and "INSTALL regex:" in out, "regexes must be printed as the original did"
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


def test_runs_on_synthetic_fixture_links_claim_to_verdict():
    rc, out, err, out_dir = _run_on(os.path.join(FIXTURES, "registry_5rows.jsonl"))
    try:
        assert rc == 0, (rc, out, err)
        claims = list(csv.DictReader(open(os.path.join(out_dir, "claims.csv"))))
        # seq 1 and 3 are CANDIDATE_SEALED claims; 1 links to NONPASS (seq 2), 3 to PASS (seq 4)
        by_seq = {c["seq"]: c for c in claims}
        assert by_seq["1"]["exact_link_outcome"] == "NONPASS", by_seq
        assert by_seq["3"]["exact_link_outcome"] == "PASS", by_seq
        inst = list(csv.DictReader(open(os.path.join(out_dir, "installs.csv"))))
        assert len(inst) == 1 and inst[0]["final_pre_verdict"] == "PASS", inst
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)
