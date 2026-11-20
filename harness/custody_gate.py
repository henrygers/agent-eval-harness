#!/usr/bin/env python3
"""Custody gate for a "cold" (fresh-context) reviewer run: was the grader primed?

Origin: the Python gate embedded in the operator's cold-review launcher script (launcher sha256
966fad31715e9d28cbd3d3a6c4c8ab5670895e9c241e0298c6f621971c48cc3d, 2026-10-20 revision; first
installed 2026-09-25, registry seq 7782). The finding behind it: the reviewer CLI injected the
builder's auto-memory index into every "cold" grader, so 21 of 21 past verdicts were primed
(a custody defect, not a correctness finding; none was retracted). The receipt is not the launch
flags but the CLI's own system/init row, which reports memory_paths.auto.

The gate logic is copied: read the stream, find the system/init row, fail closed when it is
missing, refuse any tool outside the allowed read-only set, check whether MEMORY.md exists at
the memory path the CLI reported, and withhold the verdict (write 07_VERDICT.md.TAINTED, never
07_VERDICT.md) when it does. Dropped: the launcher's reader_settings_* fields (they came from
launcher arguments that do not exist here).

Exit codes (unchanged): 0 CLEAN · 75 TAINTED or TAINTED_TOOLS · 76 UNPROVEN (no stream, no init
row, no memory path reported) · 77 UNFINISHED (no result row) · 90 preflight.

Run: python3 -I harness/custody_gate.py --stream STREAM.jsonl --out OUTDIR [--prompt PROMPT.txt] [--allowed-tools Read,Glob]
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def gate(stream, outdir, prompt=None, allowed_tools=("Read", "Glob")):
    os.makedirs(outdir, exist_ok=True)

    def emit(cust, code):
        cust["gate_exit_code"] = code
        with open(os.path.join(outdir, "CUSTODY.json"), "w") as fh:
            json.dump(cust, fh, indent=2, sort_keys=True)
            fh.write("\n")
        print(json.dumps({k: cust[k] for k in
                          ("custody", "memory_index_present", "memory_dir", "review_cwd", "gate_exit_code")
                          if k in cust}, indent=2))
        return code

    cust = {
        "schema": "cold-review-custody/v1",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stream": os.path.realpath(stream),
        "gate_sha256": sha(os.path.abspath(__file__)),
        "prompt_sha256": sha(prompt) if prompt else None,
        "allowed_tools": list(allowed_tools),
    }

    if not os.path.isfile(stream) or os.path.getsize(stream) == 0:
        cust["custody"] = "UNPROVEN"
        cust["reason"] = "stream file missing or empty -- custody cannot be established"
        return emit(cust, 76)

    rows = []
    for line in open(stream, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    init = next((r for r in rows if r.get("type") == "system" and r.get("subtype") == "init"), None)
    if init is None:
        cust["custody"] = "UNPROVEN"
        cust["reason"] = "no system/init row in stream -- the CLI never reported which memory path it used"
        return emit(cust, 76)

    cust["review_cwd"] = init.get("cwd")
    cust["session_id"] = init.get("session_id")
    cust["model"] = init.get("model")
    cust["claude_code_version"] = init.get("claude_code_version")
    cust["tools_granted"] = init.get("tools")
    res = next((r for r in reversed(rows) if r.get("type") == "result"), None)

    def quarantine():
        if res:
            text = res.get("result") or ""
            with open(os.path.join(outdir, "07_VERDICT.md.TAINTED"), "w") as fh:
                fh.write(text if text.endswith("\n") else text + "\n")
            cust["tainted_verdict_written_to"] = os.path.join(outdir, "07_VERDICT.md.TAINTED")

    if (not isinstance(cust["tools_granted"], list) or not cust["tools_granted"]
            or any(tool not in allowed_tools for tool in cust["tools_granted"])):
        cust["custody"] = "TAINTED_TOOLS"
        cust["reason"] = "init tool list missing, invalid, empty or outside %s. Verdict withheld." % ", ".join(allowed_tools)
        quarantine()
        return emit(cust, 75)
    cust["mcp_servers"] = init.get("mcp_servers")

    mem = (init.get("memory_paths") or {}).get("auto")
    cust["memory_dir"] = mem

    # The index file is what actually gets injected. Also record any sibling memory files, because a
    # present index is the injection but a populated directory is the hazard either way.
    index_present = False
    mem_files = []
    if mem:
        idx = os.path.join(mem, "MEMORY.md")
        index_present = os.path.isfile(idx)
        if index_present:
            cust["memory_index_sha256"] = sha(idx)
            cust["memory_index_bytes"] = os.path.getsize(idx)
        if os.path.isdir(mem):
            mem_files = sorted(f for f in os.listdir(mem) if f.endswith(".md"))
    else:
        # No path reported at all: treat as unproven rather than clean. Fail closed.
        cust["custody"] = "UNPROVEN"
        cust["reason"] = "init row reported no memory_paths.auto -- cannot prove the reviewer was unprimed"
        return emit(cust, 76)

    cust["memory_index_present"] = index_present
    cust["memory_dir_md_files"] = len(mem_files)
    cust["memory_dir_sample"] = mem_files[:5]

    if index_present:
        cust["custody"] = "TAINTED"
        cust["reason"] = ("the reviewer's context included the auto-memory index at %s -- it may have been "
                          "told the answer before grading. Verdict withheld." % os.path.join(mem, "MEMORY.md"))
        quarantine()
        return emit(cust, 75)

    cust["custody"] = "CLEAN"
    cust["reason"] = "no auto-memory index at the path the CLI reported using"

    if res is None:
        cust["custody"] = "UNFINISHED"
        cust["reason"] = "custody clean but the stream has no result row -- the review did not finish"
        return emit(cust, 77)
    text = res.get("result") or ""
    with open(os.path.join(outdir, "07_VERDICT.md"), "w") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")
    cust["verdict_materialised"] = True
    cust["verdict_chars"] = len(text)
    cust["verdict_sha256"] = sha(os.path.join(outdir, "07_VERDICT.md"))
    cust["verdict_line_found"] = bool(re.search(r"^### VERDICT: (PASS|NONPASS\S*)\s*$", text, re.M))
    return emit(cust, 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stream", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--allowed-tools", default="Read,Glob")
    args = ap.parse_args(argv)
    if args.prompt and not os.path.isfile(args.prompt):
        print("prompt file not found", file=sys.stderr)
        return 90
    return gate(args.stream, args.out, args.prompt, tuple(t.strip() for t in args.allowed_tools.split(",") if t.strip()))


if __name__ == "__main__":
    sys.exit(main())
