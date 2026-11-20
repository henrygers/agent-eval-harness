import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import FIXTURES, REPO, run  # noqa: E402

SCRIPT = os.path.join(REPO, "tracing", "langfuse_export_stub.py")
FIVE = os.path.join(FIXTURES, "registry_5rows.jsonl")


def test_stub_runs_on_five_row_fixture():
    tmp = tempfile.mkdtemp(prefix="lf-")
    try:
        out_path = os.path.join(tmp, "batch.json")
        rc, out, err = run(SCRIPT, "--input", FIVE, "--output", out_path, "--fixed-now", "2026-01-02T00:00:00.000Z")
        assert rc == 0, (rc, out, err)
        batch = json.load(open(out_path))
        kinds = [e["type"] for e in batch["batch"]]
        assert kinds.count("observation-create") == 5, kinds
        assert kinds.count("trace-create") == 2, kinds  # two registry ids in the fixture
        obs = [e for e in batch["batch"] if e["type"] == "observation-create"]
        levels = {e["body"]["metadata"]["seq"]: e["body"]["level"] for e in obs}
        # seq 2 is NONPASS 1 FATAL; seq 4 is PASS_0_FATAL and seq 5 INSTALLED_AFTER_0_FATAL: "0 FATAL" is not an error
        assert levels == {1: "DEFAULT", 2: "ERROR", 3: "DEFAULT", 4: "DEFAULT", 5: "DEFAULT"}, levels
        trace_ids = {e["body"]["id"] for e in batch["batch"] if e["type"] == "trace-create"}
        assert all(e["body"]["traceId"] in trace_ids for e in obs)
        assert "network: none" in out, out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_stub_is_deterministic_and_makes_no_network_import():
    src = open(SCRIPT).read()
    for banned in ("import requests", "import urllib", "import http.client", "import socket"):
        assert banned not in src, banned
    tmp = tempfile.mkdtemp(prefix="lf2-")
    try:
        a, b = os.path.join(tmp, "a.json"), os.path.join(tmp, "b.json")
        run(SCRIPT, "--input", FIVE, "--output", a, "--fixed-now", "2026-01-02T00:00:00.000Z")
        run(SCRIPT, "--input", FIVE, "--output", b, "--fixed-now", "2026-01-02T00:00:00.000Z")
        assert open(a, "rb").read() == open(b, "rb").read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
