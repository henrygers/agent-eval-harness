import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import CORPUS, FIXTURES, HARNESS, run, anchor  # noqa: E402

SCRIPT = os.path.join(HARNESS, "head_hash.py")


def test_slice_head_matches_anchor():
    a = anchor()
    rc, out, err = run(SCRIPT, "--registry", os.path.join(CORPUS, a["file"]))
    assert rc == 0, (rc, out, err)
    assert "HEAD_SEQ %d" % a["head_seq"] in out, out
    assert "HEAD_SHA256 %s" % a["head_sha256"] in out, out


def test_fixture_head_matches_recorded():
    rec = json.load(open(os.path.join(FIXTURES, "registry_5rows_head.json")))
    rc, out, err = run(SCRIPT, "--registry", os.path.join(FIXTURES, "registry_5rows.jsonl"))
    assert rc == 0, (rc, out, err)
    assert "HEAD_SEQ %d" % rec["head_seq"] in out and rec["head_sha256"] in out, out
