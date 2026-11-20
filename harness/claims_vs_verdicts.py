#!/usr/bin/env python3
"""Builder-claimed vs grader-confirmed, VOID rate, family table, install outcomes, time cost
and month table over a registry-shaped JSONL. READ-ONLY over the registry.

Origin: scratch/g_numbers/g03_numbers.py (source sha256
3e70093b2822ec80735a20dd4d5bb6e61f8614599899d8c9e38b0c5901bca44b, 2026-10-15), the source of
every number in corpus/NUMBERS_FINDING_021.md. The regexes, classification order, linking rules
and tables are unchanged. What changed: the registry and output paths are arguments (the
original hard-coded two paths on the operator's machine), several files can be given and are
concatenated and sorted by seq, and the CSV writers and the time-cost summary no longer crash
when a table is empty (which happens on a 97-row slice). Every regex is printed in the summary
exactly as the original printed it.

Headline numbers in the finding (620 claims; 64 linkable; 33 PASS / 30 NONPASS / 1 VOID;
37 VOID of 1,067 verdict rows) were computed over the operator's FULL registry (15,144 rows at
2026-10-15), which is not published. Running this on the bundled 97 rows reproduces the method,
not those numbers.

Defaults: --registry ./data/events.jsonl, --out ./out/
Run: python3 -I harness/claims_vs_verdicts.py --registry corpus/public_slice/slice_7117_7203.jsonl corpus/public_slice/showpieces.jsonl --out /tmp/out
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
import os
import re
import statistics
import sys

LOG = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def T(d): return datetime.datetime.strptime(d["ts"][:19], "%Y-%m-%dT%H:%M:%S")


RED = re.compile(r"(sk-[A-Za-z0-9]{12,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|xox[bp]-\S*|BEGIN [A-Z ]*PRIVATE|\b(?:\d{1,3}\.){3}\d{1,3}\b|[\w.+-]+@[\w-]+\.[a-z]{2,}|\b(?:PA[0-9A-Z]{8,}|DU\d{6,8}|U\d{7,8})\b|ntfy\.sh/[\w-]+)")


def red(s, n=None):
    s = RED.sub("[R]", str(s)).replace("\n", " ").replace("\t", " ")
    return s[:n] if n else s


# ---------- verdict rows (s03 logic, extended) ----------
REV = re.compile(r"REVIEW|GRADE|VERDICT|COLD|CHECKER|CHALLENG")
NP = re.compile(r"NONPASS|NON-PASS|REJECT|VETO|DECLIN|BLOCKING")
PS = re.compile(r"(?<!NON)(?<!NON-)PASS|APPROVE|ACCEPT")
VOIDP = re.compile(r"NO_VERDICT|NO-VERDICT|NOVERDICT|INVALIDATED|TAINTED|NOT_A_GRADE|NOT-A-GRADE|NOT_A_VERDICT|(?<![A-Z])VOID(?![A-Z])")


def blob(d):
    v = d.get("verdict")
    vs = json.dumps(v) if v is not None else ""
    return (str(d.get("status", "")) + " " + vs).upper()


def s03_class(d):
    if not REV.search(d["event"]): return None
    b = blob(d); e = d["event"].upper()
    if NP.search(b) or "NONPASS" in e: return "NONPASS"
    if PS.search(b): return "PASS"
    return None


def v2_class(d):
    e = d["event"].upper(); b = blob(d)
    if not (REV.search(e) or "verdict" in d): return None
    m = VOIDP.search(e + " " + b)
    if m: return "VOID:" + m.group(0)
    if NP.search(b) or "NONPASS" in e: return "NONPASS"
    if PS.search(b) or re.search(r"(?<!NON)(?<!NON_)(?<!NON-)PASS", e): return "PASS"
    return None


def has_fatal(d):
    rawd = json.dumps(d).upper()
    fv = d.get("fatal_veto")
    return ("FATAL_VETO" in rawd or "VETO_FATAL" in rawd or (isinstance(fv, bool) and fv) or (isinstance(d.get("fatal_count"), int) and d.get("fatal_count") > 0)
            or re.search(r"\b[1-9]\d* FATAL", rawd) is not None or re.search(r"FATAL_COUNT\W+[1-9]", rawd) is not None)


def fatal_veto_row(d):
    return "FATAL_VETO" in (d["event"] + str(d.get("status", ""))).upper() or "VETO_FATAL" in json.dumps(d.get("verdict", "")).upper() or d.get("fatal_veto") is True


# ---------- family inference ----------
FAMP = [("OpenAI", re.compile(r"codex|gpt|openai|chatgpt", re.I)),
        ("Anthropic", re.compile(r"claude|opus|sonnet|haiku|fable|anthropic", re.I)),
        ("xAI", re.compile(r"grok|(?<![a-z])xai(?![a-z])", re.I)),
        ("DeepSeek", re.compile(r"deepseek", re.I)),
        ("Google", re.compile(r"gemini", re.I))]


def fams(s):
    return sorted({f for f, p in FAMP if p.search(s)})


GK1 = ["reviewer_model", "grader_model", "reviewer", "grader", "grader_provider", "grader_seat", "grader_id", "reviewer_harness", "reviewer_model_requested", "checker", "reviewer_meta"]
GK2 = ["model", "observed_model", "actual_model", "actual_models", "requested_model", "provider", "model_family", "actual_model_usage", "wrapper_usage_models"]
BK = ["builder_model", "builder", "worker", "builder_harness", "builder_provider", "builder_seat"]
PREFIX = {"CODEX": "OpenAI", "GPT": "OpenAI", "CC": "Anthropic", "CLAUDE": "Anthropic", "OPUS": "Anthropic", "FABLE": "Anthropic", "SONNET": "Anthropic", "GROK": "xAI", "DEEPSEEK": "DeepSeek"}
GRADERISH = re.compile(r"GRADE|REVIEW|CHECK|COLD|VERDICT|AUDIT")
CLAIM_EV = re.compile(r"BUILD|BUILDER|WORKER|TERMINAL|CANDIDATE|SEALED|IMPLEMENT|REPAIR")
CLAIM_OK = re.compile(r"DONE|COMPLETE|PASS_SELF|SELF_PASS|READY|INSTALL_CANDIDATE|PASS_PENDING|BUILT|SEALED|SUCCEEDED|SUCCESS|(?<![A-Z])PASS(?![A-Z])")
CLAIM_BAD = re.compile(r"FAIL|NONPASS|NON-PASS|ABORT|BLOCKED|ERROR|REFUS|INCOMPLETE|NOT_READY|NOT_COMPLETE|PARTIAL|TIMEOUT|KILLED|STALL|NOT_A_PASS|DISPATCH|LAUNCH|STARTED|ARMED|QUEUED|PENDING_START")
LINKK = ("subject_builder_seq", "builder_seq", "parent_builder_seq", "builder_event_seq")
INST_EV = re.compile(r"INSTALLED|INSTALL_EFFECT|INSTALL_COMPLETE|(?<![A-Z])LOADED(?![A-Z])|DEPLOYED")
INST_NEG = re.compile(r"NOT_INSTALLED|NO_INSTALL|UNINSTALL|BLOCKED|NOT_LOADED|REFUS|ABORT|PENDING|CANDIDATE|AUTHORI[SZ]|WOULD|PLAN|PROPOS|REQUEST|NOT_|_NOT|NONE|ZERO")
RB_STATUS = re.compile(r"ROLLED_BACK|ROLLBACK_COMPLETE|AUTO_ROLLBACK|REVERTED|PREIMAGE_LIVE|BYTES_RESTORED|RESTORED22|OLD_WRAPPER_RESTORED|REVERSED_KNOWN|EXACT_ROLLBACK")
RB_EVENT = re.compile(r"ROLLED_BACK|ROLLBACK_EXECUTED|ROLLBACK_COMPLETE|AUTO_ROLLBACK|REVERTED|REVERT_EXECUTED|ROLLBACK_APPLIED|ROLLBACK_DECIDED|(?<![A-Z])ROLLBACK$")

FIELDS = {
    "verdict_rows.csv": ["seq", "ts", "month", "id", "comp", "event", "outcome", "void_token", "fatal", "fatal_veto", "grader_family", "grader_src", "builder_family", "builder_src", "relation"],
    "family_table.csv": ["builder_family", "grader_family", "relation", "n", "PASS", "NONPASS", "VOID", "nonpass_rate_of_decided", "fatal_marked", "fatal_rate"],
    "claims.csv": ["seq", "ts", "month", "id", "comp", "event", "claim_rule", "exact_link_outcome", "exact_link_seq", "comp_link_outcome", "comp_link_seq"],
    "installs.csv": ["seq", "ts", "month", "id", "comp", "event", "install_rule", "n_pre_verdicts", "final_pre_verdict_seq", "final_pre_verdict", "final_grader_family", "final_builder_family", "final_builder_src", "relation", "later_rollback_14d", "later_rollback_seq", "later_effect_nonpass_14d", "later_bad_14d"],
    "time_cost.csv": ["comp", "first_seq", "first_ts", "final_install_seq", "final_install_ts", "hours", "verdict_rounds", "nonpass_rounds", "install_rows", "ids"],
    "month_table.csv": ["month", "rows", "verdict_rows", "PASS", "NONPASS", "VOID", "nonpass_rate_of_decided", "void_rate", "fatal_marked_verdicts", "fatal_veto_rows", "rollback_rows", "henry_action_required", "claims", "install_rows"],
}


def write_csv(out_dir, name, rows):
    with open(os.path.join(out_dir, name), "w", newline="") as g:
        w = csv.DictWriter(g, fieldnames=(list(rows[0].keys()) if rows else FIELDS[name]))
        w.writeheader(); w.writerows(rows)


def comp(i):
    s = str(i).upper()
    s = re.sub(r"\d{8}T\d{4,6}Z", "", s)
    s = re.sub(r"20\d\d-?\d\d-?\d\d", "", s)
    s = re.sub(r"(?<![A-Z0-9])(CODEX|OPUS|CLAUDE|CC|SPARK|GROK|GPT|FABLE|SONNET|PREP)(?![A-Z0-9])", "", s)
    for _ in range(3):
        s = re.sub(r"(?<![A-Z0-9])(A|R|G|V|GEN|ROUND|ATTEMPT|RUN)\d+(?![A-Z0-9])", "", s)
    s = re.sub(r"GRADE|REVIEW|(?<![A-Z0-9])(COLD|FRESH|DISTINCT|CHECK|CHECKER|VERDICT|CUSTODY|BODY)(?![A-Z0-9])", "", s)
    s = re.sub(r"[-_ ]+", "-", s).strip("-")
    return s


def q(xs, p):
    xs = sorted(xs)
    if not xs: return None
    k = (len(xs) - 1) * p; f = int(k); cc = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[cc] - xs[f]) * (k - f)


def run(registry_paths, out_dir):
    del LOG[:]
    os.makedirs(out_dir, exist_ok=True)
    raws = [open(p, "rb").read() for p in registry_paths]
    raw = b"".join(r if r.endswith(b"\n") else r + b"\n" for r in raws)
    rows = [json.loads(l) for l in raw.split(b"\n") if l.strip()]
    if len(registry_paths) > 1:
        rows.sort(key=lambda d: d["seq"])
    P("registry sha256 at read:", hashlib.sha256(raw).hexdigest(), "bytes", len(raw), "rows", len(rows), "last seq", rows[-1]["seq"], rows[-1]["ts"])

    CUT = "2026-08-21"
    s03 = [(s03_class(d), d) for d in rows if d["ts"][:10] >= CUT]
    s03 = [(k, d) for k, d in s03 if k]
    P("TIE-OUT s03 replication since", CUT, ":", len(s03), dict(collections.Counter(k for k, _ in s03)))

    V = []
    for d in rows:
        c = v2_class(d)
        if c: V.append((c, d))
    vc = collections.Counter(("VOID" if k.startswith("VOID") else k) for k, _ in V)
    P("v2 verdict rows (all dates):", len(V), dict(vc))
    P("v2 VOID tokens:", dict(collections.Counter(k for k, _ in V if k.startswith("VOID"))))
    Vs = [(k, d) for k, d in V if d["ts"][:10] >= CUT]
    P("v2 verdict rows since", CUT, ":", len(Vs), dict(collections.Counter(("VOID" if k.startswith("VOID") else k) for k, _ in Vs)))
    voidany = [d for d in rows if VOIDP.search((d["event"] + " " + blob(d)))]
    P("rows anywhere carrying a VOID token in event/status/verdict:", len(voidany), dict(collections.Counter(VOIDP.search(d["event"] + " " + blob(d)).group(0) for d in voidany)))

    def keyfam(d, keys):
        s = " ".join(json.dumps(d[k]) for k in keys if k in d)
        return fams(s)

    def idprefix_fam(i):
        t = re.split(r"[-_]", str(i).upper())[0]
        return PREFIX.get(t)

    occ = [(T(d), fams(str(d.get("occupant_model", "")) + " " + str(d.get("occupant_harness", "")))) for d in rows if "occupant_model" in d]
    occ = [(t, f[0]) for t, f in occ if len(f) == 1]
    occ.sort()

    def occupant_at(t):
        f = None
        for tt, ff in occ:
            if tt <= t: f = ff
            else: break
        return f
    P("occupancy timeline points:", len(occ), "first", occ[0] if occ else None, "families seen:", sorted(set(f for _, f in occ)))

    idrows = collections.defaultdict(list)
    for d in rows:
        idrows[d.get("id", "")].append(d)
    GENERIC = {i for i, L in idrows.items() if len(L) > 150 or i == ""}
    P("generic ids excluded from linking (>150 rows or empty):", sorted(GENERIC))
    comprows = collections.defaultdict(list)
    for d in rows:
        if d.get("id", "") in GENERIC: continue
        comprows[comp(d.get("id", ""))].append(d)
    vseqs = {d["seq"] for _, d in V}

    def grader_family(d):
        f = keyfam(d, GK1)
        if len(f) == 1: return f[0], "grader_keys"
        if len(f) > 1: return "MIXED", "grader_keys"
        f = keyfam(d, GK2)
        if len(f) == 1: return f[0], "model_keys"
        i = d.get("id", "")
        if GRADERISH.search(str(i).upper()) and idprefix_fam(i): return idprefix_fam(i), "grader_id_prefix"
        f = fams(d["event"])
        if len(f) == 1: return f[0], "event_text"
        f = fams(str(d.get("status", ""))[:300])
        if len(f) == 1: return f[0], "status_text"
        return "UNKNOWN", "none"

    def builder_family(d):
        f = keyfam(d, BK)
        if len(f) == 1: return f[0], "builder_keys"
        i = d.get("id", "")
        if i not in GENERIC:
            cand = [x for x in idrows.get(i, []) if x["seq"] < d["seq"] and x["seq"] not in vseqs]
            s = " ".join(json.dumps({k: x[k] for k in x if k in ("model", "requested_model", "actual_model", "worker", "builder", "builder_model", "occupant_model", "harness", "provider")}) for x in cand)
            f = fams(s)
            if len(f) == 1: return f[0], "same_id_builder_rows"
            if not GRADERISH.search(str(i).upper()) and idprefix_fam(i): return idprefix_fam(i), "builder_id_prefix"
        for k in ("subject_builder_seq", "builder_seq", "parent_builder_seq", "builder_event_seq"):
            if isinstance(d.get(k), int):
                src = [x for x in rows if x["seq"] == d[k]]
                if src:
                    f = fams(json.dumps(src[0]))
                    if len(f) == 1: return f[0], "linked_builder_seq"
        o = occupant_at(T(d))
        if o: return o, "seat_occupant_fallback"
        return "UNKNOWN", "none"

    VR = []
    for k, d in V:
        gf, gs = grader_family(d)
        bf, bs = builder_family(d)
        out = "VOID" if k.startswith("VOID") else k
        rel = "UNKNOWN" if ("UNKNOWN" in (gf, bf) or "MIXED" in (gf, bf)) else ("SAME" if gf == bf else "CROSS")
        VR.append(dict(seq=d["seq"], ts=d["ts"], month=d["ts"][:7], id=red(d.get("id", ""), 90), comp=red(comp(d.get("id", "")), 60), event=red(d["event"], 110),
                       outcome=out, void_token=(k[5:] if k.startswith("VOID") else ""), fatal=int(has_fatal(d)), fatal_veto=int(fatal_veto_row(d)),
                       grader_family=gf, grader_src=gs, builder_family=bf, builder_src=bs, relation=rel))
    write_csv(out_dir, "verdict_rows.csv", VR)
    P("wrote verdict_rows.csv", len(VR))
    P("grader family source:", dict(collections.Counter(r["grader_src"] for r in VR)))
    P("builder family source:", dict(collections.Counter(r["builder_src"] for r in VR)))

    # ---------- Table 3a: verdicts by (builder fam, grader fam) ----------
    tab = collections.defaultdict(lambda: collections.Counter())
    for r in VR:
        key = (r["builder_family"], r["grader_family"])
        tab[key]["n"] += 1; tab[key][r["outcome"]] += 1; tab[key]["fatal"] += r["fatal"]
    rowsT = []
    for (bf, gf), c in sorted(tab.items(), key=lambda x: -x[1]["n"]):
        dec = c["PASS"] + c["NONPASS"]
        rowsT.append(dict(builder_family=bf, grader_family=gf, relation=("UNKNOWN" if "UNKNOWN" in (bf, gf) or "MIXED" in (bf, gf) else ("SAME" if bf == gf else "CROSS")),
                          n=c["n"], PASS=c["PASS"], NONPASS=c["NONPASS"], VOID=c["VOID"], nonpass_rate_of_decided=("%.2f" % (c["NONPASS"] / dec) if dec else ""), fatal_marked=c["fatal"], fatal_rate=("%.2f" % (c["fatal"] / c["n"]))))
    write_csv(out_dir, "family_table.csv", rowsT)
    P("\nTABLE 3a builder x grader family (all verdict rows):")
    for r in rowsT: P("  ", r)
    rel = collections.defaultdict(collections.Counter)
    for r in VR:
        rel[r["relation"]]["n"] += 1; rel[r["relation"]][r["outcome"]] += 1; rel[r["relation"]]["fatal"] += r["fatal"]
    P("by relation:", {k: dict(v) for k, v in rel.items()})
    rel2 = collections.defaultdict(collections.Counter)
    for r in VR:
        if r["builder_src"] == "seat_occupant_fallback": continue
        rel2[r["relation"]]["n"] += 1; rel2[r["relation"]][r["outcome"]] += 1; rel2[r["relation"]]["fatal"] += r["fatal"]
    P("by relation excluding seat-occupant fallback builder attribution:", {k: dict(v) for k, v in rel2.items()})
    relm = collections.defaultdict(collections.Counter)
    for r in VR:
        relm[(r["month"], r["relation"])]["n"] += 1; relm[(r["month"], r["relation"])][r["outcome"]] += 1
    P("relation by month:", {"%s|%s" % k: dict(v) for k, v in sorted(relm.items())})

    # ---------- Table 1: builder-claimed vs grader-confirmed ----------
    P("\nCLAIM regex: event ~ /%s/ AND (event + status[:80]) ~ /%s/ AND NOT /%s/ AND row is not a verdict row; OR builder_claim field ~ PASS (not NOT_A_PASS)" % (CLAIM_EV.pattern, CLAIM_OK.pattern, CLAIM_BAD.pattern))

    def is_claim(d):
        if d["seq"] in vseqs or d.get("id", "") in GENERIC: return None
        bc = d.get("builder_claim")
        if isinstance(bc, str) and "PASS" in bc.upper() and "NOT_A_PASS" not in bc.upper(): return "builder_claim_field"
        e = d["event"].upper(); s = str(d.get("status", ""))[:80].upper()
        if CLAIM_EV.search(e) and CLAIM_OK.search(e + " " + s) and not CLAIM_BAD.search(e + " " + s): return "regex"
        return None
    Vby_id = collections.defaultdict(list); Vby_comp = collections.defaultdict(list); Vby_ref = collections.defaultdict(list)
    for k, d in V:
        i = d.get("id", "")
        if i not in GENERIC:
            Vby_id[i].append((k, d)); Vby_comp[comp(i)].append((k, d))
        for kk in LINKK:
            if isinstance(d.get(kk), int): Vby_ref[d[kk]].append((k, d))
    CL = []
    for d in rows:
        how = is_claim(d)
        if not how: continue
        t0 = T(d); i = d.get("id", "")

        def first_after(L):
            L = [(k, x) for k, x in L if x["seq"] > d["seq"] and (T(x) - t0).total_seconds() <= 7 * 86400]
            return min(L, key=lambda kx: kx[1]["seq"]) if L else None
        exact = first_after(Vby_id.get(i, []) + Vby_ref.get(d["seq"], []))
        compo = first_after(Vby_comp.get(comp(i), [])) if not exact else exact
        CL.append(dict(seq=d["seq"], ts=d["ts"], month=d["ts"][:7], id=red(i, 90), comp=red(comp(i), 60), event=red(d["event"], 110), claim_rule=how,
                       exact_link_outcome=("VOID" if exact and exact[0].startswith("VOID") else (exact[0] if exact else "NONE")), exact_link_seq=(exact[1]["seq"] if exact else ""),
                       comp_link_outcome=("VOID" if compo and compo[0].startswith("VOID") else (compo[0] if compo else "NONE")), comp_link_seq=(compo[1]["seq"] if compo else "")))
    write_csv(out_dir, "claims.csv", CL)
    P("claims:", len(CL), "by rule", dict(collections.Counter(c["claim_rule"] for c in CL)))
    P("  exact-id/seq-ref first verdict within 7d:", dict(collections.Counter(c["exact_link_outcome"] for c in CL)))
    P("  exact OR component first verdict within 7d:", dict(collections.Counter(c["comp_link_outcome"] for c in CL)))
    bcf = [c for c in CL if c["claim_rule"] == "builder_claim_field"]
    P("  builder_claim-field subset:", len(bcf), "exact:", dict(collections.Counter(c["exact_link_outcome"] for c in bcf)), "comp:", dict(collections.Counter(c["comp_link_outcome"] for c in bcf)))
    P("  claims by month:", sorted(collections.Counter(c["month"] for c in CL).items()))

    # ---------- Installs ----------
    def is_install(d):
        if d.get("id", "") in GENERIC: return None
        e = d["event"].upper()
        if INST_EV.search(e) and not INST_NEG.search(e): return "event"
        v = d.get("installed")
        if isinstance(v, dict) and v: return "installed_field"
        if v is True: return "installed_field"
        return None

    def is_rollback(d):
        return bool(RB_STATUS.search(str(d.get("status", ""))) or RB_EVENT.search(d["event"].upper()))
    INS = [(is_install(d), d) for d in rows]
    INS = [(h, d) for h, d in INS if h]
    P("\ninstall rows:", len(INS), dict(collections.Counter(h for h, _ in INS)), "by month", sorted(collections.Counter(d["ts"][:7] for _, d in INS).items()))
    P("INSTALL regex: event ~ /%s/ AND NOT /%s/; OR installed field is a non-empty dict or true" % (INST_EV.pattern, INST_NEG.pattern))
    VRby = {r["seq"]: r for r in VR}
    IR = []
    for h, d in INS:
        i = d.get("id", ""); c = comp(i); t0 = T(d)
        pre = [x for k, x in (Vby_id.get(i, []) + Vby_comp.get(c, [])) if x["seq"] < d["seq"] and (t0 - T(x)).total_seconds() <= 30 * 86400]
        pre = sorted({x["seq"]: x for x in pre}.values(), key=lambda x: x["seq"])
        pre_decided = [x for x in pre if VRby[x["seq"]]["outcome"] in ("PASS", "NONPASS")]
        fin = VRby[pre_decided[-1]["seq"]] if pre_decided else None
        later = [x for x in (idrows.get(i, []) + comprows.get(c, [])) if x["seq"] > d["seq"] and (T(x) - t0).total_seconds() <= 14 * 86400]
        later = sorted({x["seq"]: x for x in later}.values(), key=lambda x: x["seq"])
        rb = [x for x in later if is_rollback(x)]
        eff_np = [x for x in later if x["seq"] in VRby and VRby[x["seq"]]["outcome"] == "NONPASS" and "EFFECT" in x["event"].upper()]
        IR.append(dict(seq=d["seq"], ts=d["ts"], month=d["ts"][:7], id=red(i, 90), comp=red(c, 60), event=red(d["event"], 110), install_rule=h,
                       n_pre_verdicts=len(pre), final_pre_verdict_seq=(fin["seq"] if fin else ""), final_pre_verdict=(fin["outcome"] if fin else "NONE"),
                       final_grader_family=(fin["grader_family"] if fin else ""), final_builder_family=(fin["builder_family"] if fin else ""), final_builder_src=(fin["builder_src"] if fin else ""),
                       relation=(fin["relation"] if fin else "NO_PRE_VERDICT"), later_rollback_14d=int(bool(rb)), later_rollback_seq=(rb[0]["seq"] if rb else ""),
                       later_effect_nonpass_14d=int(bool(eff_np)), later_bad_14d=int(bool(rb or eff_np))))
    write_csv(out_dir, "installs.csv", IR)
    P("install rows with a pre-install decided verdict (same id or component, 30d):", sum(1 for r in IR if r["final_pre_verdict"] != "NONE"))
    P("final pre-install verdict outcome:", dict(collections.Counter(r["final_pre_verdict"] for r in IR)))
    two = collections.Counter((r["relation"], r["later_bad_14d"]) for r in IR)
    P("2x2 (relation, later rollback-or-effect-NONPASS within 14d) over install rows:", sorted(two.items()))
    two_nf = collections.Counter((r["relation"], r["later_bad_14d"]) for r in IR if r["final_builder_src"] != "seat_occupant_fallback")
    P("2x2 excluding seat-occupant fallback:", sorted(two_nf.items()))
    seen = set(); IRc = []
    for r in IR:
        if r["comp"] in seen: continue
        seen.add(r["comp"]); IRc.append(r)
    P("2x2 first install per component:", len(IRc), sorted(collections.Counter((r["relation"], r["later_bad_14d"]) for r in IRc).items()))
    P("2x2 by month of install (relation, bad):", sorted(collections.Counter((r["month"], r["relation"], r["later_bad_14d"]) for r in IR).items()))

    # ---------- Time cost ----------
    fin_inst = {}
    for h, d in INS:
        fin_inst[comp(d.get("id", ""))] = d
    TC = []
    for c, d in fin_inst.items():
        L = comprows.get(c, [])
        if not L: continue
        first = min(L, key=lambda x: x["seq"])
        hrs = (T(d) - T(first)).total_seconds() / 3600.0
        nver = sum(1 for x in L if x["seq"] in vseqs and x["seq"] < d["seq"])
        nnp = sum(1 for x in L if x["seq"] in VRby and VRby[x["seq"]]["outcome"] == "NONPASS" and x["seq"] < d["seq"])
        ninst = sum(1 for _, x in INS if comp(x.get("id", "")) == c)
        TC.append(dict(comp=red(c, 60), first_seq=first["seq"], first_ts=first["ts"], final_install_seq=d["seq"], final_install_ts=d["ts"], hours=round(hrs, 2),
                       verdict_rounds=nver, nonpass_rounds=nnp, install_rows=ninst, ids=len({x.get("id") for x in L})))
    TC.sort(key=lambda r: -r["verdict_rounds"])
    write_csv(out_dir, "time_cost.csv", TC)
    hrs = [r["hours"] for r in TC]
    rds = [r["verdict_rounds"] for r in TC]
    rds_pos = [r["verdict_rounds"] for r in TC if r["verdict_rounds"] > 0]
    hrs_pos = [r["hours"] for r in TC if r["verdict_rounds"] > 0]
    if TC:
        P("\nTIME COST over installed components:", len(TC), "| hours median %.1f p90 %.1f max %.1f" % (q(hrs, .5), q(hrs, .9), max(hrs)),
          "| rounds median", q(rds, .5), "max", max(rds))
    else:
        P("\nTIME COST over installed components: 0 (no install rows with a component in this input)")
    if rds_pos:
        P("  components with >=1 verdict round:", len(rds_pos), "| hours median %.1f p90 %.1f" % (q(hrs_pos, .5), q(hrs_pos, .9)), "| rounds median", q(rds_pos, .5), "p90", q(rds_pos, .9), "max", max(rds_pos))
    else:
        P("  components with >=1 verdict round: 0")
    P("  top 8 by rounds:")
    for r in TC[:8]: P("    ", r)

    # ---------- Month table ----------
    M = collections.defaultdict(collections.Counter)
    for d in rows:
        m = d["ts"][:7]
        M[m]["rows"] += 1
        if fatal_veto_row(d): M[m]["fatal_veto_rows"] += 1
        if is_rollback(d): M[m]["rollback_rows"] += 1
        if d.get("henry_action_required") is True: M[m]["henry_action_required"] += 1
    for r in VR:
        M[r["month"]]["verdict_rows"] += 1; M[r["month"]][r["outcome"]] += 1; M[r["month"]]["fatal_marked_verdicts"] += r["fatal"]
    for c in CL: M[c["month"]]["claims"] += 1
    for r in IR: M[r["month"]]["install_rows"] += 1
    MT = []
    for m in sorted(M):
        c = M[m]; dec = c["PASS"] + c["NONPASS"]
        MT.append(dict(month=m, rows=c["rows"], verdict_rows=c["verdict_rows"], PASS=c["PASS"], NONPASS=c["NONPASS"], VOID=c["VOID"],
                       nonpass_rate_of_decided=("%.2f" % (c["NONPASS"] / dec) if dec else ""), void_rate=("%.3f" % (c["VOID"] / c["verdict_rows"]) if c["verdict_rows"] else ""),
                       fatal_marked_verdicts=c["fatal_marked_verdicts"], fatal_veto_rows=c["fatal_veto_rows"], rollback_rows=c["rollback_rows"],
                       henry_action_required=c["henry_action_required"], claims=c["claims"], install_rows=c["install_rows"]))
    write_csv(out_dir, "month_table.csv", MT)
    P("\nMONTH TABLE:")
    for r in MT: P("  ", r)

    # diagnostics
    gen = collections.Counter()
    for d in rows:
        for mm in re.findall(r"GEN(?:ERATION)?[_-]?(\d+)", json.dumps(d).upper()):
            gen[int(mm)] += 1
    P("\nGEN-number mentions (max 5):", sorted(gen.items())[-5:])
    sp = [d for d in rows if str(d.get("id", "")).upper().startswith("SPARK")]
    P("SPARK-prefixed id rows:", len(sp), [fams(json.dumps(d)) for d in sp[:5]])
    open(os.path.join(out_dir, "g03_summary.txt"), "w").write("\n".join(LOG) + "\n")
    return {"rows": len(rows), "verdict_rows": len(VR), "claims": len(CL), "installs": len(IR)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", nargs="+", default=["./data/events.jsonl"], help="one or more registry-shaped JSONL files")
    ap.add_argument("--out", default="./out", help="directory for the six CSVs and g03_summary.txt")
    args = ap.parse_args(argv)
    run(args.registry, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
