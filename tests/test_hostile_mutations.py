import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import CORPUS, HARNESS, run  # noqa: E402

SCRIPT = os.path.join(HARNESS, "hostile_mutations.py")


def test_every_attack_class_is_rejected():
    rc, out, err = run(SCRIPT, "--data", CORPUS)
    assert rc == 0, (rc, out[-2000:], err)
    v = json.loads(out)
    assert v["status"] == "PASS" and v["cases_failed"] == 0, v
    names = {r["name"]: r for r in v["results"]}
    for required in ("hostile_per_row_edits_rejected", "hostile_substitution_with_rechain_is_invented_and_rejected",
                     "hostile_fixture_symlink_alias_rejected", "hostile_fixture_member_symlink_escape_rejected",
                     "bundled_slice_untouched"):
        assert names[required]["status"] == "PASS", names[required]
    assert names["hostile_per_row_edits_rejected"]["detail"]["tampered_copies_rejected"] == 87 * 3
    assert names["hostile_substitution_with_rechain_is_invented_and_rejected"]["detail"]["internally_chain_valid"] is True
