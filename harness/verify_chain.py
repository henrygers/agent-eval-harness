#!/usr/bin/env python3
"""Verify a hash-chained slice of an AI-agent work record. Standard library only.

Origin: verify.py from the public slice (source sha256
2fb3fc9df6bd549ee2c757447b289096f19b1f9ce70768869c800e9302098a46, published 2026-10-15 at
github.com/henrygers/agent-receipts). The checks and their messages are unchanged. Two things
were added: the data directory is a parameter instead of the script's own folder, and the
checks sit in functions so the hostile-mutation harness and the tests can call them.

Rule: each row's "prev_event_sha256" must equal the sha256 of the previous physical line of
the record (UTF-8 bytes, without the trailing newline).

Data directory, first match wins:
  1. --data DIR
  2. $RECEIPTS_DATA
  3. ./data            (if that directory exists)
  4. <repo>/corpus/public_slice   (the bundled slice)

Exits 0 if everything verifies; exits 1 naming the first failure.
Run: python3 -I harness/verify_chain.py [--data DIR]
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


class VerifyError(Exception):
    pass


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fail(msg):
    raise VerifyError(msg)


def load(data_dir, name):
    data = open(os.path.join(data_dir, name), "rb").read()
    if not data.endswith(b"\n"):
        fail("%s: file must end with a newline" % name)
    out = []
    for i, line in enumerate(data[:-1].split(b"\n")):
        try:
            row = json.loads(line)
            out.append((row["seq"], row["prev_event_sha256"], line))
        except (ValueError, KeyError) as e:
            fail("%s line %d: not a record row (%s)" % (name, i + 1, e))
    return data, out


def resolve_data_dir(arg):
    if arg:
        return arg
    env = os.environ.get("RECEIPTS_DATA")
    if env:
        return env
    if os.path.isdir("./data"):
        return "./data"
    return os.path.join(REPO, "corpus", "public_slice")


def verify(data_dir, out=print):
    """Run both checks. Returns (rows, links, head, digest). Raises VerifyError on the first failure."""
    # 1. Slice: the first row links to ANCHOR.json; every later row is recomputed from the row before it.
    anchor = json.load(open(os.path.join(data_dir, "ANCHOR.json")))
    _, rows = load(data_dir, anchor["file"])
    expect, cur_seq = anchor["predecessor_sha256"], anchor["predecessor_seq"]
    for seq, prev, line in rows:
        if seq != cur_seq + 1:
            fail("slice: seq %s follows seq %s (gap or reorder)" % (seq, cur_seq))
        if prev != expect:
            fail("slice: link into seq %s is broken (expected %s, row says %s)" % (seq, expect, prev))
        expect, cur_seq = sha(line), seq
    if len(rows) != anchor["rows"] or cur_seq != anchor["last_seq"]:
        fail("slice: row count or final seq differs from ANCHOR.json")
    head = expect
    if head != anchor["head_sha256"]:
        fail("slice: head hash %s differs from ANCHOR.json" % head)
    out("slice:      %d of %d links verify (%d recomputed from row bytes, 1 matched to ANCHOR.json)"
        % (len(rows), len(rows), len(rows) - 1))

    # 2. Showpieces: every row's own bytes must hash to its recorded value; links
    #    between showpieces that sit next to each other in the record are recomputed.
    side = json.load(open(os.path.join(data_dir, "showpieces_anchors.json")))
    data, srows = load(data_dir, "showpieces.jsonl")
    by_seq, links = {}, 0
    for seq, prev, line in srows:
        if sha(line) != side["row_sha256_by_seq"].get(str(seq)):
            fail("showpieces: seq %s bytes do not match their recorded hash" % seq)
        if prev != side["predecessor_sha256_by_seq"].get(str(seq)):
            fail("showpieces: seq %s predecessor hash differs from showpieces_anchors.json" % seq)
        if seq - 1 in by_seq:
            if sha(by_seq[seq - 1]) != prev:
                fail("showpieces: link from seq %s into seq %s is broken" % (seq - 1, seq))
            links += 1
        by_seq[seq] = line
    digest = sha(data)
    if digest != side["file_sha256"] or len(srows) != len(side["row_sha256_by_seq"]):
        fail("showpieces: file digest %s or row count differs from showpieces_anchors.json" % digest)
    out("showpieces: %d of %d rows match their recorded hashes; %d of %d links between them recomputed"
        % (len(srows), len(srows), links, links))

    out("%d of %d links verify" % (len(rows) + links, len(rows) + links))
    out("slice head hash (seq %d): %s" % (cur_seq, head))
    out("showpieces digest:        %s" % digest)
    return len(rows), links, head, digest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="directory holding ANCHOR.json, the slice, showpieces.jsonl, showpieces_anchors.json")
    args = ap.parse_args(argv)
    data_dir = resolve_data_dir(args.data)
    try:
        verify(data_dir)
    except VerifyError as e:
        print("FAIL:", e)
        return 1
    except (OSError, ValueError, KeyError) as e:
        print("FAIL:", "%s: %s" % (type(e).__name__, e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
