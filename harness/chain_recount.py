#!/usr/bin/env python3
"""Read-only independent recount of a hash-chained registry file.

Origin: public_writeup/tools/w04_chain_check.py (source sha256
2084415236ed68110397cf2570b63db738bfaf74cf9bc4f64c6740611f22aa7d, 2026-10-15), the script
behind the public claim "13,047 rows since 22 August 2026 and every link verifies". Logic kept;
the registry path and the cut seq are now arguments, and an optional anchor hash lets the first
row of a slice be checked instead of counted as bad.

For every row with seq >= CUT: does prev_event_sha256 equal sha256 of the previous physical
line (without its trailing newline)? Also counts rows containing the string FATAL_VETO (a crude
count: the curated figure in the record is 37, this string count gives more) and the date span.
Never writes.

Defaults: --registry ./data/events.jsonl, --cut 2083 (the first row of the verified chain in the
operator's record). Run on the bundled slice:
  python3 -I harness/chain_recount.py --registry corpus/public_slice/slice_7117_7203.jsonl --cut 7117 --anchor-sha <ANCHOR.json predecessor_sha256>
"""
import argparse
import hashlib
import json
import sys


def recount(path, cut, anchor_sha=None, out=print):
    prev_line = None
    rows = good = bad = missing = fatal_veto = 0
    first_ts = last_ts = last_seq = None
    with open(path, "rb") as f:
        for raw in f:
            line = raw.rstrip(b"\n")
            try:
                row = json.loads(line)
            except Exception:
                prev_line = line
                continue
            s = row.get("seq")
            if isinstance(s, int) and s >= cut:
                rows += 1
                first_ts = first_ts or row.get("ts")
                last_ts = row.get("ts")
                last_seq = s
                p = row.get("prev_event_sha256")
                if p is None:
                    missing += 1
                elif prev_line is not None and hashlib.sha256(prev_line).hexdigest() == p:
                    good += 1
                elif prev_line is None and anchor_sha is not None and p == anchor_sha:
                    good += 1
                else:
                    bad += 1
                if "FATAL_VETO" in line.decode("utf-8", "replace"):
                    fatal_veto += 1
            prev_line = line
    out("rows seq>=%d: %d" % (cut, rows))
    out("links good: %d  bad: %d  missing prev field: %d" % (good, bad, missing))
    out("first ts: %s  last ts: %s  last seq: %s" % (first_ts, last_ts, last_seq))
    out("rows containing the string FATAL_VETO (crude): %d" % fatal_veto)
    return {"rows": rows, "good": good, "bad": bad, "missing": missing, "fatal_veto": fatal_veto,
            "first_ts": first_ts, "last_ts": last_ts, "last_seq": last_seq}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", default="./data/events.jsonl")
    ap.add_argument("--cut", type=int, default=2083)
    ap.add_argument("--anchor-sha", default=None,
                    help="sha256 the first row in the file should link to (from ANCHOR.json); without it that link counts as bad")
    args = ap.parse_args(argv)
    r = recount(args.registry, args.cut, args.anchor_sha)
    return 0 if r["bad"] == 0 and r["rows"] > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
