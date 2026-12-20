"""Score the eight fictional handover cases by ID.

Baseline logic, labels and CLI totals are kept from the original. The only change is the join:
cases, answer-key rows and the recorded reader labels are paired by exact case ID (H1..H8),
never by row order. Bad input raises InputError (exit status 2) with a plain message. Checks use
explicit raises, not assert, so they still run under python -O. Standard library only.

Usage: python3 check_case.py --answers out/answers.csv OR python3 check_case.py [folder]   (folder holds cases.md and key.md; default: this file's folder)
"""
import csv
import re
import sys
from pathlib import Path

# Recorded reader labels in the original H1 through H8 order.
READER_PAIRS = [
    ('H1', 'COMPLETE'), ('H2', 'INCOMPLETE'), ('H3', 'REVIEW'), ('H4', 'INCOMPLETE'),
    ('H5', 'COMPLETE'), ('H6', 'COMPLETE'), ('H7', 'INCOMPLETE'), ('H8', 'REVIEW'),
]
LABELS = ('COMPLETE', 'INCOMPLETE', 'REVIEW')


class InputError(Exception):
    pass


def _dups(ids):
    seen, dup = set(), []
    for i in ids:
        if i in seen and i not in dup:
            dup.append(i)
        seen.add(i)
    return dup


def _reader(pairs):
    ids = [i for i, _ in pairs]
    if _dups(ids):
        raise InputError('duplicate reader IDs: ' + ', '.join(_dups(ids)))
    if len(pairs) != 8:
        raise InputError('expected 8 reader labels, found %d' % len(pairs))
    _check_ids('reader', ids, {f'H{number}' for number in range(1, 9)})
    for i, lab in pairs:
        if lab not in LABELS:
            raise InputError('reader label for %s is not one of %s: %r' % (i, '/'.join(LABELS), lab))
    return dict(pairs)


def parse_key(text):
    pairs = []
    for line in text.splitlines():
        m = re.match(r'^\| (H\d+) \|', line)
        if m:
            parts = line.split('|')
            if len(parts) < 4:
                raise InputError('key row %s is malformed' % m[1])
            pairs.append((m[1], parts[3].strip()))
    return pairs


def parse_cases(text):
    parts = re.split(r'^## Case (\S+)[ \t]*$', text, flags=re.M)
    return list(zip(parts[1::2], parts[2::2]))  # [(id, block)] in file order


def _check_ids(kind, ids, expected):
    d = _dups(ids)
    if d:
        raise InputError('duplicate %s IDs: %s' % (kind, ', '.join(d)))
    unknown = sorted(set(ids) - set(expected))
    if unknown:
        raise InputError('unknown %s IDs: %s' % (kind, ', '.join(unknown)))
    missing = sorted(set(expected) - set(ids))
    if missing:
        raise InputError('missing %s IDs: %s' % (kind, ', '.join(missing)))


def score(cases_text, key_text, reader_pairs=READER_PAIRS):
    """Return (output_lines, [baseline_score, reader_score]). Raises InputError on bad input."""
    reader = _reader(reader_pairs)
    cases = parse_cases(cases_text)
    key_pairs = parse_key(key_text)
    _check_ids('case', [i for i, _ in cases], reader)
    _check_ids('key', [i for i, _ in key_pairs], reader)
    key = dict(key_pairs)
    for i, want in key.items():
        if want not in LABELS:
            raise InputError('key label for %s is not one of %s: %r' % (i, '/'.join(LABELS), want))
    scores = [0, 0]
    out = []
    for cid, block in cases:  # case-file order, as the original printed
        want, answer = key[cid], reader[cid]
        m = re.search(r'Subject ID(?: requested)?: ([\w-]+)', block)
        n = re.search(r'D = ([\d-]+)', block)
        if not m or not n:
            raise InputError('case %s lacks a Subject ID or a D date' % cid)
        subject, day = m[1], n[1]
        current = {}
        rows = [[x.strip() for x in line.split('|')[1:-1]] for line in block.splitlines() if line.startswith('| H')]
        for r in rows:
            if len(r) != 9:
                raise InputError('case %s has a row with %d fields, expected 9: %s' % (cid, len(r), r[0] if r else '?'))
        for _, filed, _, _, sid, _, item, action, detail in sorted(rows, key=lambda r: r[1]):
            if sid != subject or item not in ('A', 'B', 'C') or action not in ('AUTHORISE', 'WITHDRAW', 'RESTORE'):
                continue
            expiry = re.search(r'Expires ([\d-]+)', detail)
            current[item] = action != 'WITHDRAW' and (expiry is None or expiry[1] >= day)
        base = 'INCOMPLETE' if False in current.values() else 'REVIEW' if len(current) < 3 else 'COMPLETE'
        scores[0] += base == want
        scores[1] += answer == want
        out.append(' '.join([cid, base, answer, want]))
    out.append('Baseline, recorded reader %s' % scores)
    return out, scores


def read_answers(path):
    if path.stat().st_size > 16384:
        raise InputError("Expected a small CSV with eight decisions")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle, strict=True)
        if next(rows, None) != ["case", "label"]:
            raise InputError("Expected header case,label")
        pairs = []
        for row in rows:
            if len(row) != 2:
                raise InputError("Each row needs a case and decision")
            cid, label = (x.strip() for x in row)
            if not re.fullmatch(r"H[1-8]", cid) or label not in LABELS:
                raise InputError("Use H1 through H8 and COMPLETE, INCOMPLETE or REVIEW")
            pairs.append((cid, label))
    return pairs


def main(argv):
    custom = len(argv) == 3 and argv[1] == "--answers"
    if not custom and (len(argv) > 2 or (len(argv) == 2 and argv[1].startswith("-"))):
        print("Usage: python3 check_case.py [folder] or --answers out/answers.csv", file=sys.stderr)
        return 2
    folder = Path(argv[1]) if len(argv) == 2 else Path(__file__).resolve().parent
    try:
        pairs = read_answers(Path(argv[2])) if custom else READER_PAIRS
        lines, totals = score((folder / "cases.md").read_text(encoding="utf-8"),
                              (folder / "key.md").read_text(encoding="utf-8"), pairs)
        if custom:
            print("Case  Shortcut  Submitted  Expected")
            unsafe = []
            for line in lines[:-1]:
                cid, _, submitted, expected = line.split()
                if submitted == "COMPLETE" and expected != "COMPLETE":
                    unsafe.append(cid)
                print(line)
            print("Packet labels correct: %d/8" % totals[1])
            print("Marked complete too soon:", ", ".join(unsafe) or "none")
            print("Check item states and evidence manually against key.md.")
        else:
            print(chr(10).join(lines))
    except (InputError, OSError, UnicodeError, csv.Error) as error:
        print("INPUT REJECTED:", error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
