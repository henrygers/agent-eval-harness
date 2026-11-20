#!/usr/bin/env python3
"""Langfuse trace-export STUB: turn a registry-shaped JSONL (seq, ts, event, id, status,
verdict, ...) into a Langfuse-compatible ingestion batch (trace-create + observation-create
events) written to a JSON file. No network call is made, ever. Standard library only.

Mapping (one registry id = one trace; one row = one observation of type EVENT):
  trace.id          deterministic UUID derived from sha256(id)   (so re-runs are idempotent)
  trace.name        the registry id
  trace.timestamp   ts of the first row with that id
  trace.tags        ["registry"] plus the row's epoch, plus "has_nonpass" / "has_fatal" / "has_void" when seen
  observation.id    deterministic UUID derived from sha256("seq:<seq>")
  observation.name  the event name
  observation.level ERROR for NONPASS / FATAL / VOID / TAINTED / ROLLBACK rows, WARNING for HOLD / MISS /
                    DECLINED, DEFAULT otherwise
  observation.statusMessage  the row's status (truncated to 500 chars)
  observation.metadata       seq, prev_event_sha256, owner, effects, verdict, and every scalar field

Credentials are placeholders only. Nothing is read from them here; a real exporter would POST the
batch to $LANGFUSE_HOST/api/public/ingestion with HTTP basic auth (public key as user, secret key as
password). Set them in your environment, never in this file:
  LANGFUSE_PUBLIC_KEY   e.g. pk-lf-...   (placeholder, no value here)
  LANGFUSE_SECRET_KEY   e.g. sk-lf-...   (placeholder, no value here)
  LANGFUSE_HOST         e.g. https://cloud.langfuse.com or your self-hosted URL

The batch shape follows the public Langfuse ingestion API as this author recalls it; it has NOT
been validated against a live Langfuse server (no network from the build machine). Treat it as a
starting point, not a certified client.

Run: python3 -I tracing/langfuse_export_stub.py --input tests/fixtures/registry_5rows.jsonl --output /tmp/batch.json
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import uuid

ERROR_TOKENS = ("NONPASS", "FATAL", "VOID", "TAINTED", "ROLLBACK", "ROLLED_BACK", "INVALID", "FALSE_GREEN", "RETRACTED")
WARN_TOKENS = ("HOLD", "MISS", "DECLINED", "UNPROVEN", "UNACCEPTED", "SUPERSEDED", "UNINSTALLED")
# "0 FATAL", "FATAL_COUNT 0", "NO_FATAL" are the GOOD outcome of a FATAL-veto gate, not an error.
# (First test run flagged PASS_0_FATAL as ERROR; that is the false-red twin of a false green.)
NEUTRAL = re.compile(r"(?<!\d)0[ _]FATAL(?![A-Z0-9])|FATAL_COUNT\W{0,3}0(?!\d)|NO_FATAL|ZERO_FATAL")
ENV_PLACEHOLDERS = ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_HOST")


def det_uuid(text):
    return str(uuid.UUID(hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]))


def level_for(row):
    blob = (str(row.get("event", "")) + " " + str(row.get("status", "")) + " " + json.dumps(row.get("verdict", ""))).upper()
    blob = NEUTRAL.sub(" ", blob)
    if any(t in blob for t in ERROR_TOKENS):
        return "ERROR"
    if any(t in blob for t in WARN_TOKENS):
        return "WARNING"
    return "DEFAULT"


def scalar_metadata(row):
    md = {}
    for k, v in row.items():
        if isinstance(v, (str, int, float, bool)) or v is None:
            md[k] = v
        else:
            md[k] = json.dumps(v, separators=(",", ":"))[:500]
    return md


def build_batch(rows, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    traces = {}
    events = []
    for row in rows:
        tid = str(row.get("id") or "seq:%s" % row.get("seq"))
        if tid not in traces:
            traces[tid] = {"id": det_uuid("trace:" + tid), "name": tid, "timestamp": row.get("ts"),
                           "tags": sorted({"registry", str(row.get("epoch") or "no-epoch")}), "metadata": {"first_seq": row.get("seq")}}
        tr = traces[tid]
        lvl = level_for(row)
        if lvl == "ERROR":
            blob = (str(row.get("event", "")) + " " + str(row.get("status", ""))).upper()
            for tag, tok in (("has_nonpass", "NONPASS"), ("has_fatal", "FATAL"), ("has_void", "VOID")):
                if tok in blob and tag not in tr["tags"]:
                    tr["tags"].append(tag)
        events.append({
            "id": det_uuid("obs-event:%s" % row.get("seq")),
            "type": "observation-create",
            "timestamp": now,
            "body": {
                "id": det_uuid("obs:%s" % row.get("seq")),
                "traceId": tr["id"],
                "type": "EVENT",
                "name": str(row.get("event")),
                "startTime": row.get("ts"),
                "level": lvl,
                "statusMessage": str(row.get("status", ""))[:500],
                "metadata": scalar_metadata(row),
            },
        })
    batch = []
    for tid, tr in traces.items():
        batch.append({"id": det_uuid("trace-event:" + tid), "type": "trace-create", "timestamp": now, "body": tr})
    batch.extend(events)
    return {"batch": batch, "metadata": {"source": "registry-jsonl", "traces": len(traces), "observations": len(events)}}


def load_rows(path):
    rows = []
    with open(path, "rb") as fh:
        for i, line in enumerate(fh):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except ValueError as e:
                raise SystemExit("line %d: not JSON (%s)" % (i + 1, e))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="registry-shaped JSONL")
    ap.add_argument("--output", required=True, help="where to write the ingestion batch JSON")
    ap.add_argument("--fixed-now", default=None, help="ISO timestamp to stamp the events with (for reproducible tests)")
    args = ap.parse_args(argv)
    rows = load_rows(args.input)
    batch = build_batch(rows, args.fixed_now)
    with open(args.output, "w") as fh:
        json.dump(batch, fh, indent=2, sort_keys=True)
        fh.write("\n")
    missing = [k for k in ENV_PLACEHOLDERS if not os.environ.get(k)]
    print("rows %d -> traces %d, observations %d -> %s" % (len(rows), batch["metadata"]["traces"], batch["metadata"]["observations"], args.output))
    print("network: none. To send for real, set %s and POST the batch yourself; %s"
          % (", ".join(ENV_PLACEHOLDERS), ("all three are unset here" if len(missing) == 3 else "unset: %s" % ", ".join(missing) if missing else "env vars present (values never printed)")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
