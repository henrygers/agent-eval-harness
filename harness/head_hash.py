#!/usr/bin/env python3
"""Print the head seq, timestamp and sha256 of the last line of a registry file (no trailing
newline), the same convention the next row's prev_event_sha256 uses.

Origin: public_writeup/tools/w06_head_hash.py (source sha256
68d5116c961435f668f21fbf85f9ad0212bce22f82a1b25f91767bfc5f256ade, 2026-10-15). This is the
script that produced the published REGISTRY_HEAD.json (seq 15133) on the day of posting, so
that anyone holding the hash can later check that no row up to that seq was changed. Logic
kept; the path is an argument. Default --registry ./data/events.jsonl.

On the bundled slice it prints seq 7203 and the head hash recorded in ANCHOR.json.
"""
import argparse
import hashlib
import json
import sys


def head(path):
    last = None
    with open(path, "rb") as f:
        for raw in f:
            if raw.strip():
                last = raw.rstrip(b"\n")
    if last is None:
        raise ValueError("empty file")
    row = json.loads(last)
    return row.get("seq"), row.get("ts"), hashlib.sha256(last).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", default="./data/events.jsonl")
    args = ap.parse_args(argv)
    seq, ts, h = head(args.registry)
    print("HEAD_SEQ", seq, "ts", ts)
    print("HEAD_SHA256", h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
