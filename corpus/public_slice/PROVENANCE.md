# Provenance of corpus/public_slice/

These four files are copied BYTE-EXACT (no provenance header line inside them, because a header
would break the hash chain, the file digest and the verifier). Copied 2026-11-05 (UTC) by seat PEPE
from `<estate>/SEAT_FLOKI_.../public_slice/`, dated 2026-10-15. They are the same bytes that have
been public since 2026-10-15 at https://github.com/henrygers/agent-receipts (repo created
2026-10-15T02:42:43Z; last push 2026-10-15T21:54:50Z, read with `gh repo view` on 2026-11-05).

| file | sha256 (this copy = source = public) | what it is |
|---|---|---|
| slice_7117_7203.jsonl | f8ec616e8697ba277efe8cc9d7fd2acd63fc7bc9bf2d9599100c3399afcb01dd | 87 consecutive registry rows, seq 7117-7203, 2026-09-19 00:17-02:19 UTC |
| showpieces.jsonl | ccfb67c2de80ae0a9862a0dfd17ad21fe9b53df5e70c041c26779cfdb3355c62 | 10 single rows chosen to show specific events (2083, 3326, 7714, 7782, 14866, 14873, 14874, 15127-15129) |
| ANCHOR.json | 3c1ade9b76d4ca254e6e2ff2f0b109bdf016ac28661d90059efd04c002f65b6d | predecessor hash of row 7117 and head hash of row 7203 |
| showpieces_anchors.json | 30f91ef8ea1b3a7dc8ff772193cebb86b4501408a9126b429325bdac436f75fc | per-row hashes, predecessor hashes and the file digest for the showpieces |

Hash rule for every row: `prev_event_sha256` = sha256 of the previous physical line of the record
(UTF-8 bytes, without its trailing newline). `harness/verify_chain.py` checks it.

What the rows still contain (read by hand, already disclosed in the public SCAN_REPORT of 2026-10-15):
the operator's first name inside a folder name in paths; in showpiece 7782 only, six home-directory
paths carrying the operator's Linux account name (they cannot be edited without breaking the row's
hash); agent-harness session and message UUIDs; AI vendor, model and broker names; per-run AI cost
fields in seven slice rows. No network address, email, hostname, key, token, password or broker
account identifier (0 hits in every fail class of that scan, re-scanned here: see SANITISATION_REPORT.md).
