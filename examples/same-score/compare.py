#!/usr/bin/env python3
"""Compare two private, single-choice grade exports without inferring identity."""

import argparse
from collections import defaultdict
import json
import re
import sys


IDENTITY = ("sample", "epoch", "scorer", "instance")
FIELDS = set(IDENTITY) | {"grade", "choice"}
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
DUPLICATE = object()
SIDES = ("live", "rescored")
ACTIONS = {
    "HOLD": "Keep live grades. Resolve missing, invalid or duplicate records and rerun on complete exports.",
    "REVIEW": "Keep live grades pending review. Check each change against saved selections and scoring rules.",
    "MATCH": "No differences in supplied fields. Verify export completeness and identity mapping before replacement.",
}


def collect_fields(pairs):
    # Retain an intact identity even when a payload field is repeated.
    fields = {}
    for name, value in pairs:
        fields[name] = DUPLICATE if name in fields else value
    return fields


def problem(obj, name):
    value = obj.get(name)
    if name not in obj:
        return f"missing {name}"
    if value is DUPLICATE:
        return f"duplicate {name}"
    if name == "epoch":
        valid = type(value) is int and value >= 1
    elif name == "grade":
        valid = type(value) is int and value in (0, 1)
    else:
        valid = isinstance(value, str) and TOKEN.fullmatch(value)
    if not valid:
        return f"invalid {name}"


def parse_row(raw, line):
    # Nonstandard numeric constants fail like null, keeping identifiable rows.
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=collect_fields,
                         parse_constant=lambda _: None)
    except (ValueError, RecursionError):
        return None, dict(line=line, errors=["invalid JSON or UTF-8"])
    if not isinstance(obj, dict):
        return None, dict(line=line, errors=["expected object"])

    errors = [problem(obj, field) for field in IDENTITY]
    key = None if any(errors) else tuple(obj[field] for field in IDENTITY)
    errors.extend([problem(obj, "grade"), problem(obj, "choice")])
    errors = [error for error in errors if error]
    if obj.keys() - FIELDS:
        errors.append("unexpected fields")
    if errors:
        return key, dict(line=line, errors=errors)
    return key, dict(line=line, grade=obj["grade"], choice=obj["choice"])


def read_export(path):
    groups = defaultdict(list)
    unkeyed = []
    counts = dict(rows=0, invalid_rows=0, unkeyed_rows=0)
    with open(path, "rb") as source:
        for number, raw in enumerate(source, 1):
            key, row = parse_row(raw, number)
            counts["rows"] += 1
            if "errors" in row:
                counts["invalid_rows"] += 1
            if key is None:
                unkeyed.append(row)
                counts["unkeyed_rows"] += 1
            else:
                groups[key].append(row)
    return groups, unkeyed, counts


def bucket(rows):
    if not rows:
        state = "missing"
    elif len(rows) > 1:
        state = "ambiguous"
    elif "errors" in rows[0]:
        state = "invalid"
    else:
        state = "usable"
    return dict(state=state, rows=rows)


def classify(left, right):
    if left["state"] != "usable" or right["state"] != "usable":
        return "excluded"
    a, b = left["rows"][0], right["rows"][0]
    if a["grade"] != b["grade"]:
        return "both" if a["choice"] != b["choice"] else "grade_only"
    return "choice_only" if a["choice"] != b["choice"] else "same"


def totals():
    counts = dict(keys=0, paired=0, excluded=0, same=0, grade_only=0,
                  choice_only=0, both=0, grade_flips=0, choice_changes=0,
                  gains=0, losses=0)
    for side in SIDES:
        counts[side] = dict(keys=0, usable=0, ambiguous=0, invalid=0,
                            missing=0, paired_correct=0)
    return counts


def tally(counts, case):
    kind = case["kind"]
    counts["keys"] += 1
    counts[kind] += 1
    for side in SIDES:
        state = case[side]["state"]
        counts[side][state] += 1
        if state != "missing":
            counts[side]["keys"] += 1
    if kind == "excluded":
        return
    counts["paired"] += 1
    for side in SIDES:
        counts[side]["paired_correct"] += case[side]["rows"][0]["grade"]
    if kind in ("grade_only", "both"):
        counts["grade_flips"] += 1
        counts["gains" if case["rescored"]["rows"][0]["grade"] else "losses"] += 1
    if kind in ("choice_only", "both"):
        counts["choice_changes"] += 1


def check_plan(path, observed, paired):
    """Check coverage against independently declared identities without inventing grades."""
    expected, errors = set(), []
    with open(path, "rb") as plan:
        for number, raw in enumerate(plan, 1):
            try:
                obj = json.loads(raw.decode("utf-8"), object_pairs_hook=collect_fields)
            except (ValueError, RecursionError):
                obj = None
            if (not isinstance(obj, dict) or set(obj) != set(IDENTITY)
                    or any(problem(obj, field) for field in IDENTITY)):
                errors.append(dict(line=number, problem="invalid expected identity"))
                continue
            key = tuple(obj[field] for field in IDENTITY)
            if key in expected:
                errors.append(dict(line=number, problem="duplicate expected identity"))
            expected.add(key)
    if errors or not expected:
        return dict(status="invalid", errors=errors or [dict(problem="empty plan")])

    def identities(keys):
        return [dict(zip(IDENTITY, key)) for key in sorted(keys)]

    return dict(status="covered" if observed == paired == expected else "incomplete",
                expected=len(expected), paired_expected=len(expected & paired),
                absent_both=identities(expected-observed), unexpected=identities(observed-expected))


def compare(live_path, rescored_path, expected_path=None):
    live, loose_live, live_counts = read_export(live_path)
    rescored, loose_new, new_counts = read_export(rescored_path)
    overall = totals()
    instances = defaultdict(totals)
    cases = []
    paired = set()
    observed = live.keys() | rescored.keys()
    for key in sorted(observed):
        left = bucket(live.get(key, []))
        right = bucket(rescored.get(key, []))
        case = dict(zip(IDENTITY, key), kind=classify(left, right),
                    live=left, rescored=right)
        tally(overall, case)
        tally(instances[key[2:]], case)
        if case["kind"] != "excluded":
            paired.add(key)
        if case["kind"] != "same":
            cases.append(case)

    if loose_live or loose_new or overall["excluded"] or not overall["paired"]:
        decision = "HOLD"
    elif cases:
        decision = "REVIEW"
    else:
        decision = "MATCH"
    coverage = (check_plan(expected_path, observed, paired)
                if expected_path is not None else dict(status="unchecked"))
    if coverage["status"] == "covered" and (loose_live or loose_new):
        coverage["status"] = "incomplete"
    action = ACTIONS[decision]
    if coverage["status"] in ("invalid", "incomplete"):
        decision = "HOLD"
        action = "Keep live grades. Reconcile the plan with both exports before replacement."
    elif coverage["status"] == "covered" and decision == "MATCH":
        action = "Supplied grades and choices agree for the planned keys. Verify the plan and label mapping."
    return dict(decision=decision, action=action, coverage=coverage,
                inputs=dict(live=live_counts, rescored=new_counts),
                overall=overall,
                by_scorer=[dict(scorer=name, instance=instance, **counts)
                           for (name, instance), counts in sorted(instances.items())],
                cases=cases, unkeyed=dict(live=loose_live, rescored=loose_new))


def rate(correct, paired):
    return f"{correct}/{paired} ({correct / paired:.2%})" if paired else "n/a (0 paired)"


def summary(label, counts):
    n = counts["paired"]
    print(f"{label}  paired {n} of {counts['keys']} union keys, excluded {counts['excluded']}")
    for side in SIDES:
        s = counts[side]
        print(f"  {side:8} keys {s['keys']}, usable {s['usable']}, "
              f"ambiguous {s['ambiguous']}, invalid {s['invalid']}, missing {s['missing']}")
    print("  Paired correct  " + " -> ".join(
        rate(counts[side]["paired_correct"], n) for side in SIDES))
    print(f"  Grade flips {counts['grade_flips']} (gains {counts['gains']}, losses {counts['losses']}), "
          f"choice changes {counts['choice_changes']}, unchanged {counts['same']}")
    print(f"  Grade only {counts['grade_only']}, choice only {counts['choice_only']}, both {counts['both']}")


def describe(row):
    detail = (", ".join(row["errors"]) if "errors" in row
              else f"grade={row['grade']} choice={row['choice']}")
    return f"L{row['line']} {detail}"


def show(report):
    print(report["decision"], report["action"], sep="  ")
    plan = report["coverage"]
    if plan["status"] == "unchecked":
        print("Plan unchecked. A case missing from both exports will be invisible.")
    elif plan["status"] == "invalid":
        print("Invalid plan", json.dumps(plan["errors"]))
    else:
        print(f"Plan {plan['status']}. Paired {plan['paired_expected']} of {plan['expected']} expected keys.")
        for category in ("absent_both", "unexpected"):
            for row in plan[category]:
                print(category, *(f"{field}={row[field]}" for field in IDENTITY))
    for side in SIDES:
        info = report["inputs"][side]
        print(f"{side:8} {info['rows']} rows, {info['invalid_rows']} invalid "
              f"(including {info['unkeyed_rows']} without a usable key)")
    summary("All", report["overall"])
    for group in report["by_scorer"]:
        summary(f"Scorer {group['scorer']} instance {group['instance']}", group)
    for case in report["cases"]:
        print(case["kind"], *(f"{field}={case[field]}" for field in IDENTITY))
        for side in SIDES:
            entry = case[side]
            print(f"  {side:8} {entry['state']}", *map(describe, entry["rows"]), sep="  ")
    for side in SIDES:
        for row in report["unkeyed"][side]:
            print("unkeyed", side, describe(row))


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Exit 0 MATCH, 1 REVIEW, 2 HOLD or usage error, 3 file error. "
        "See README.md for the exact JSONL schema."))
    parser.add_argument("live")
    parser.add_argument("rescored")
    parser.add_argument("--expected", help="independent JSONL plan with the four identity fields")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args()
    try:
        report = compare(args.live, args.rescored, args.expected)
    except OSError as exc:
        print(f"Cannot read export {exc.filename!r} ({exc.strerror})", file=sys.stderr)
        return 3
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        show(report)
    return {"MATCH": 0, "REVIEW": 1, "HOLD": 2}[report["decision"]]


if __name__ == "__main__":
    sys.exit(main())
