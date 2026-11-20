import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import CORPUS, FIXTURES, HARNESS, run, anchor  # noqa: E402

SCRIPT = os.path.join(HARNESS, "chain_recount.py")


def test_bundled_slice_links_all_good_with_anchor():
    a = anchor()
    rc, out, err = run(SCRIPT, "--registry", os.path.join(CORPUS, a["file"]), "--cut", str(a["first_seq"]),
                       "--anchor-sha", a["predecessor_sha256"])
    assert rc == 0, (rc, out, err)
    assert "rows seq>=%d: %d" % (a["first_seq"], a["rows"]) in out, out
    assert "links good: %d  bad: 0  missing prev field: 0" % a["rows"] in out, out
    assert "last seq: %d" % a["last_seq"] in out, out


def test_without_anchor_first_link_counts_as_bad():
    a = anchor()
    rc, out, err = run(SCRIPT, "--registry", os.path.join(CORPUS, a["file"]), "--cut", str(a["first_seq"]))
    assert rc == 1, (rc, out, err)
    assert "links good: %d  bad: 1" % (a["rows"] - 1) in out, out


def test_synthetic_fixture_chain():
    rc, out, err = run(SCRIPT, "--registry", os.path.join(FIXTURES, "registry_5rows.jsonl"), "--cut", "1",
                       "--anchor-sha", "0" * 64)
    assert rc == 0, (rc, out, err)
    assert "links good: 5  bad: 0" in out, out
