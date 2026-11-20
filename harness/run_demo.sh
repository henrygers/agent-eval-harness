#!/usr/bin/env bash
# One-command demo: verify the bundled slice, then prove the verifier refuses tampered copies.
# Standard library Python 3 only. No network. No arguments.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(dirname "$HERE")"
DATA="$REPO/corpus/public_slice"
echo "== verify_chain over $DATA"
python3 -I "$HERE/verify_chain.py" --data "$DATA"
echo
echo "== head_hash of the slice (must equal ANCHOR.json head_sha256)"
python3 -I "$HERE/head_hash.py" --registry "$DATA/slice_7117_7203.jsonl"
echo
echo "== hostile_mutations: every tampered copy must be rejected"
python3 -I "$HERE/hostile_mutations.py" --data "$DATA" | python3 -I -c 'import json,sys; v=json.load(sys.stdin); print(v["status"], v["cases_passed"], "of", v["cases_total"], "attack classes held;", [r["detail"] for r in v["results"] if r["name"]=="hostile_per_row_edits_rejected"][0])'
