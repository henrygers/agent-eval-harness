#!/usr/bin/env python3
"""Zero-effect hostile checks against the chain verifier: every tampered copy of the bundled
slice must be rejected, and an "invented history" (a substituted row with every later link
recomputed, so the chain is internally valid) must still be rejected by the pinned head hash.

Origin: A05D_INDEPENDENT_GRADE_RETRY_ATTACKS_20260818.py (source sha256
d4331d84e6abbd1d31bde3ecaec3ba65f44bd1190068e4ed84139e131ce77f27, 2026-08-18), the fresh
hostile-attack half of an independent grade in which the subject passed 14 of 14 attacks and
the grade still came back NONPASS because the exam's own supplied pin was 62 hex characters
long (a defect in the exam, not the subject). The original was welded to one packet on one
machine and to the field name prev_sha256. Its functions chain_breaks, exact_prefix_accepted,
verify_fixture_tree and record are kept with their checks intact; the chain field, first seq,
expected line count and pinned digest are now parameters, and the attack list runs over the
bundled slice. The same idea as the 388 tampered copies in the public GRADE.md (2026-10-15).

Attacks: per-row byte edits (3 per row), truncation, extension with a correctly-linked forged
row, substitution, substitution + rechain (invented history), row deletion, row swap, row
duplicate, CRLF line endings, missing final newline, a symlink alias in place of the data
directory, a symlink in place of a member file. Prints a JSON report; exit 0 only if every
attack was rejected and the untampered slice still verifies.

Run: python3 -I harness/hostile_mutations.py [--data DIR]
"""
import argparse
import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # -I keeps the script dir off sys.path; add it back for the local import
sys.dont_write_bytecode = True
import verify_chain  # noqa: E402

SEQ_FIELD = "seq"
PREV_FIELD = "prev_event_sha256"


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def raw_lines(path):
    value = open(path, "rb").read().splitlines(keepends=True)
    if not value or any(not line.endswith(b"\n") for line in value):
        raise AssertionError("bad line framing: %s" % path)
    return [line[:-1] for line in value]


def chain_breaks(lines, first_seq=1, anchor_prev=None):
    """A05D chain_breaks, generalised: seq must run first_seq, first_seq+1, ...; every row's
    PREV_FIELD must equal sha256 of the previous line (or anchor_prev for the first row)."""
    breaks = []
    previous = None
    for number, raw in enumerate(lines, first_seq):
        row = json.loads(raw)
        if type(row) is not dict or row.get(SEQ_FIELD) != number:
            breaks.append(number)
        elif previous is None:
            if anchor_prev is not None and row.get(PREV_FIELD) != anchor_prev:
                breaks.append(number)
        elif row.get(PREV_FIELD) != sha(previous):
            breaks.append(number)
        previous = raw
    return breaks


def exact_prefix_accepted(raw, expected_lines, expected_sha, first_seq, anchor_prev):
    """A05D exact_prefix_accepted, generalised: exact line count, every line newline-terminated,
    zero chain breaks, and the whole file hashes to the pinned digest."""
    lines = raw.splitlines(keepends=True)
    if len(lines) != expected_lines or any(not line.endswith(b"\n") for line in lines):
        return False
    stripped = [line[:-1] for line in lines]
    return chain_breaks(stripped, first_seq, anchor_prev) == [] and sha(raw) == expected_sha


def verify_fixture_tree(root, expected):
    """A05D verify_fixture_tree: the root must be a real directory, every member a regular file
    with one hard link, no symlinks, no duplicate inodes, and the set of (path, sha256) exact."""
    info = os.lstat(root)
    if not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise AssertionError("fixture root is not a real directory")
    observed = {}
    inodes = set()
    for dirpath, dirnames, filenames in os.walk(root):
        for name in sorted(filenames):
            member = os.path.join(dirpath, name)
            member_info = os.lstat(member)
            if not stat.S_ISREG(member_info.st_mode) or stat.S_ISLNK(member_info.st_mode) or member_info.st_nlink != 1:
                raise AssertionError("unsafe fixture member: %s" % member)
            identity = (member_info.st_dev, member_info.st_ino)
            if identity in inodes:
                raise AssertionError("duplicate fixture inode: %s" % member)
            inodes.add(identity)
            observed[os.path.relpath(member, root)] = sha(open(member, "rb").read())
    if observed != expected:
        raise AssertionError("fixture tree does not match exact manifest")


def record(results, name, fn):
    try:
        detail = fn()
        results.append({"name": name, "status": "PASS", "detail": detail})
    except Exception as exc:
        results.append({"name": name, "status": "NONPASS", "detail": "%s:%s" % (type(exc).__name__, exc)})


def verifier_rejects(data_dir):
    """True if verify_chain refuses the directory (prints nothing)."""
    try:
        verify_chain.verify(data_dir, out=lambda *_: None)
        return False
    except verify_chain.VerifyError:
        return True
    except (OSError, ValueError, KeyError):
        return True


def copy_with(data_dir, slice_name, new_slice_bytes):
    tmp = tempfile.mkdtemp(prefix="hostile-")
    for name in os.listdir(data_dir):
        src = os.path.join(data_dir, name)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(tmp, name))
    with open(os.path.join(tmp, slice_name), "wb") as fh:
        fh.write(new_slice_bytes)
    return tmp


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="slice directory (same resolution as verify_chain.py)")
    ap.add_argument("--edits-per-row", type=int, default=3)
    args = ap.parse_args(argv)
    data_dir = verify_chain.resolve_data_dir(args.data)
    anchor = json.load(open(os.path.join(data_dir, "ANCHOR.json")))
    slice_name = anchor["file"]
    slice_path = os.path.join(data_dir, slice_name)
    original = open(slice_path, "rb").read()
    lines = raw_lines(slice_path)
    first_seq = anchor["first_seq"]
    anchor_prev = anchor["predecessor_sha256"]
    pinned_sha = sha(original)  # the pin: the bundled bytes as shipped (A05D pinned the fixture's whole-file sha256)
    results = []
    tmpdirs = []

    def joined(ls):
        return b"".join(l + b"\n" for l in ls)

    record(results, "untampered_slice_verifies", lambda: {"rows": len(lines), "head": verify_chain.verify(data_dir, out=lambda *_: None)[2]}
           if not verifier_rejects(data_dir) else (_ for _ in ()).throw(AssertionError("bundled slice does not verify")))
    record(results, "untampered_slice_is_exact_pinned_prefix", lambda: {"lines": len(lines), "sha256": pinned_sha}
           if exact_prefix_accepted(original, len(lines), pinned_sha, first_seq, anchor_prev)
           else (_ for _ in ()).throw(AssertionError("pinned prefix check failed on the bundled bytes")))

    # 1. per-row byte edits: every edited copy must be rejected, JSON kept valid where possible
    def row_edits():
        n = 0
        for i, raw in enumerate(lines):
            row = json.loads(raw)
            variants = []
            r1 = dict(row); r1["event"] = str(row.get("event", "")) + "X"; variants.append(json.dumps(r1, separators=(",", ":")).encode())
            r2 = dict(row); r2["ts"] = "1999-01-01T00:00:00Z"; variants.append(json.dumps(r2, separators=(",", ":")).encode())
            variants.append(raw + b" ")  # trailing space inside the line: JSON still valid
            for v in variants[: args.edits_per_row]:
                mutated = list(lines); mutated[i] = v
                d = copy_with(data_dir, slice_name, joined(mutated)); tmpdirs.append(d)
                if not verifier_rejects(d):
                    raise AssertionError("edit of row index %d accepted" % i)
                n += 1
        return {"tampered_copies_rejected": n}
    record(results, "hostile_per_row_edits_rejected", row_edits)

    # 2. truncation (short prefix) and extension with a correctly-linked forged row
    short = joined(lines[:-1])
    d = copy_with(data_dir, slice_name, short); tmpdirs.append(d)
    record(results, "hostile_prefix_truncation_short_rejected", lambda: "rejected_%d_lines" % (len(lines) - 1)
           if verifier_rejects(d) and not exact_prefix_accepted(short, len(lines), pinned_sha, first_seq, anchor_prev)
           else (_ for _ in ()).throw(AssertionError("short prefix accepted")))
    forged = json.loads(lines[-1]); forged[SEQ_FIELD] = forged[SEQ_FIELD] + 1; forged["event"] = "FORGED_APPEND"; forged[PREV_FIELD] = sha(lines[-1])
    extended = joined(lines + [json.dumps(forged, separators=(",", ":")).encode()])
    d2 = copy_with(data_dir, slice_name, extended); tmpdirs.append(d2)
    record(results, "hostile_extension_with_linked_forged_row_rejected", lambda: {"internally_chain_valid": chain_breaks([l for l in extended.splitlines()], first_seq, anchor_prev) == [], "rejected": True}
           if verifier_rejects(d2) and not exact_prefix_accepted(extended, len(lines), pinned_sha, first_seq, anchor_prev)
           else (_ for _ in ()).throw(AssertionError("forged extension accepted")))

    # 3. substitution, then substitution with every later link recomputed (invented history)
    idx = min(9, len(lines) - 1)
    substituted = list(lines)
    row = json.loads(substituted[idx]); row["event"] = "HOSTILE_SUBSTITUTION"
    substituted[idx] = json.dumps(row, separators=(",", ":")).encode("utf-8")
    sub_raw = joined(substituted)
    d3 = copy_with(data_dir, slice_name, sub_raw); tmpdirs.append(d3)
    record(results, "hostile_line_substitution_rejected", lambda: "chain_or_pin_rejected"
           if verifier_rejects(d3) and not exact_prefix_accepted(sub_raw, len(lines), pinned_sha, first_seq, anchor_prev)
           else (_ for _ in ()).throw(AssertionError("substitution accepted")))
    rechained = list(substituted)
    for index in range(idx + 1, len(rechained)):
        current = json.loads(rechained[index])
        current[PREV_FIELD] = sha(rechained[index - 1])
        rechained[index] = json.dumps(current, separators=(",", ":")).encode("utf-8")
    rechained_raw = joined(rechained)
    d4 = copy_with(data_dir, slice_name, rechained_raw); tmpdirs.append(d4)
    record(results, "hostile_substitution_with_rechain_is_invented_and_rejected", lambda: {
        "internally_chain_valid": chain_breaks(rechained, first_seq, anchor_prev) == [],
        "pinned_prefix_match": False,
        "rejected_by_head_hash": True,
    } if chain_breaks(rechained, first_seq, anchor_prev) == [] and sha(rechained_raw) != pinned_sha
         and not exact_prefix_accepted(rechained_raw, len(lines), pinned_sha, first_seq, anchor_prev) and verifier_rejects(d4)
      else (_ for _ in ()).throw(AssertionError("rechained invented history not rejected")))

    # 4. structural: delete, swap, duplicate, CRLF, missing final newline
    def structural():
        out = {}
        variants = {
            "delete_middle_row": joined(lines[:idx] + lines[idx + 1:]),
            "swap_two_rows": joined(lines[:idx] + [lines[idx + 1], lines[idx]] + lines[idx + 2:]),
            "duplicate_row": joined(lines[:idx + 1] + [lines[idx]] + lines[idx + 1:]),
            "crlf_line_endings": b"".join(l + b"\r\n" for l in lines),
            "missing_final_newline": original[:-1],
        }
        for name, raw in variants.items():
            dd = copy_with(data_dir, slice_name, raw); tmpdirs.append(dd)
            if not verifier_rejects(dd):
                raise AssertionError("%s accepted" % name)
            out[name] = "rejected"
        return out
    record(results, "hostile_structural_changes_rejected", structural)

    # 5. fixture-tree custody: symlink alias root and symlink member (A05D's two symlink attacks)
    manifest = {n: sha(open(os.path.join(data_dir, n), "rb").read()) for n in os.listdir(data_dir) if os.path.isfile(os.path.join(data_dir, n))}
    clean = tempfile.mkdtemp(prefix="hostile-clean-"); tmpdirs.append(clean)
    for n in manifest:
        shutil.copyfile(os.path.join(data_dir, n), os.path.join(clean, n))
    record(results, "fixture_manifest_and_real_file_boundary", lambda: {"members": len(manifest)}
           if not verify_fixture_tree(clean, manifest) else (_ for _ in ()).throw(AssertionError("unreachable")))

    def symlink_root_attack():
        with tempfile.TemporaryDirectory(prefix="hostile-root-") as parent:
            alias = os.path.join(parent, "fixture-alias")
            os.symlink(clean, alias, target_is_directory=True)
            try:
                verify_fixture_tree(alias, manifest)
            except AssertionError:
                return "rejected"
            raise AssertionError("symlinked root accepted as fixture")
    record(results, "hostile_fixture_symlink_alias_rejected", symlink_root_attack)

    def symlink_member_attack():
        with tempfile.TemporaryDirectory(prefix="hostile-member-") as parent:
            copied = os.path.join(parent, "fixture")
            shutil.copytree(clean, copied)
            os.unlink(os.path.join(copied, slice_name))
            os.symlink(os.path.join(clean, slice_name), os.path.join(copied, slice_name))
            try:
                verify_fixture_tree(copied, manifest)
            except AssertionError:
                return "rejected"
            raise AssertionError("symlink member accepted")
    record(results, "hostile_fixture_member_symlink_escape_rejected", symlink_member_attack)

    # 6. the bundled data was not touched
    record(results, "bundled_slice_untouched", lambda: {"sha256": sha(open(slice_path, "rb").read())}
           if open(slice_path, "rb").read() == original else (_ for _ in ()).throw(AssertionError("bundled slice changed")))

    for d in tmpdirs:
        shutil.rmtree(d, ignore_errors=True)

    passed = sum(item["status"] == "PASS" for item in results)
    value = {
        "schema": "hostile-mutations-over-public-slice/v1",
        "status": "PASS" if passed == len(results) else "NONPASS",
        "cases_total": len(results),
        "cases_passed": passed,
        "cases_failed": len(results) - passed,
        "zero_effects": True,
        "results": results,
    }
    print(json.dumps(value, indent=2, sort_keys=True))
    return 0 if value["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
