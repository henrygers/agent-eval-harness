<!-- PROVENANCE: copied 2026-11-05 (UTC) by seat PEPE from <estate>/SEAT_FLOKI_.../findings/021_THE_NUMBERS_ONLY_HENRY_CAN_PUBLISH.md (source dated 2026-10-15, source sha256 d8716a677ebbb4b50e38c263e1002ac1176a4d0260ad1c1eaa7692258309ed5d). No redactions; text identical to the source. g03_numbers.py referred to here is harness/claims_vs_verdicts.py in this repo (paths parameterised, logic kept). -->

# 021 The numbers only Henry can publish

Research seat for Floki, 2026-10-15. Read-only. Nothing published. Scripts and CSVs: `scratch/g_numbers/` (g03_numbers.py is the source of every number below; g03_summary.txt is its output). Registry read at sha256 `5a7bddc8…aa40d`, 15,144 rows, last seq 15144.

## Verdict
- **The record supports two numbers.** (a) Builder-claimed vs grader-confirmed: of 620 builder success claims, only 64 can be tied by id to a later verdict; of those 64, the first grade was 33 PASS, 30 NONPASS and 1 VOID. That means about half of linkable claims did not survive their first grade. (b) VOID rate: 37 of 1,067 verdict rows (3.5%).
- **The record does not support "cross-family review beats same-family review."** Families are known for both sides of only 263 of 1,067 verdict rows. Same-family rows sit mostly in August and cross-family rows mostly in September, so the two are confounded by date and by the rule changes. Only one install can be attributed to a cross-family final verdict, and none to a same-family one. The outcome comparison cannot be made from the record. It needs the trial below.

## Definitions (exact regexes are in g03_numbers.py and printed in g03_summary.txt)
- **Verdict row:** event matches `REVIEW|GRADE|VERDICT|COLD|CHECKER|CHALLENG`, or the row has a `verdict` key. Class order: VOID token, then NONPASS, then PASS. Tie-out: prior s03 logic now gives 730 since 08-21 (was 726; registry grew 15 rows). PROVEN.
- **Claim:** a non-verdict build/worker/terminal row with a success token and no failure or dispatch token, or a `builder_claim` field containing PASS.
- **Link:** first verdict within 7 days with the same `id` or citing the claim's seq. "Component" links strip attempt/date suffixes; INFERRED.
- **Family:** grader/reviewer keys, then model keys, then id prefix, then event text. Builder falls back to the seat occupant at the time for 381 rows; INFERRED.

## T1 Builder-claimed vs grader-confirmed — PROVEN (claims.csv)
| Link | Claims | Linked | PASS | NONPASS | VOID | Unlinked |
|---|---|---|---|---|---|---|
| exact id / seq | 620 | 64 | 33 | 30 | 1 | 556 (90%) |
| + component (INFERRED) | 620 | 185 | 68 | 107 | 10 | 435 |
| `builder_claim` field only | 45 | 1 | 1 | 0 | 0 | 44 |

## T2 VOID / no-verdict — PROVEN (verdict_rows.csv)
37 of 1,067 verdict rows are VOID (3.5%); since 08-21 the figure is 37 of 807 (4.6%). By token: NO_VERDICT 30, INVALIDATED 3, TAINTED 1, NOT_A_GRADE 1, NOT_A_VERDICT 1, VOID 1. October has 0 VOID rows out of 73. One TAINTED row, seq 7782, voided 21 earlier verdicts. Counting those 21 gives at least 5.3% (INFERRED).

## T3 Family — PROVEN counts, INFERRED attribution (family_table.csv)
| Relation | n | PASS | NONPASS | VOID | NONPASS % of decided | FATAL-marked |
|---|---|---|---|---|---|---|
| Same family | 137 | 81 | 55 | 1 | 40% | 1 |
| Cross family | 126 | 59 | 66 | 1 | 53% | 29 |
| Unknown | 804 | 414 | 355 | 35 | 46% | 40 |

- **Confound by month (same/cross):** August 89/11; September 47/95. FATAL markers start in September (August has 0), so the FATAL gap reflects when the rule arrived, not which family graded.
- **Within September:** cross 54% NONPASS, same 17%. Within August: 55% vs 52%.
- **Stricter attribution:** dropping the occupant-fallback rows leaves cross-family at 22 rows.
- **Outcome 2x2:** there are 134 install rows, and 18 of them have a linked pre-install decided verdict.
  - Cross family, later rollback within 14 days: 0 of 1 (seq 14794).
  - Same family: 0 of 5. All five are regex artefacts (seq 1721–1763, grade rows on a component named "ATOMIC_INSTALLED"), so there are 0 genuine same-family installs.
  - Unknown family: 2 of 12.
  - No linked verdict: 1 of 116.
- **Result:** the record cannot support the outcome question. After 26 August the rule required different-vendor graders, so a same-family arm barely exists after that date.

## T4 Time cost — PROVEN for linked ids, lower bound (time_cost.csv)
- 118 installed components. Only 13 have at least one linked verdict round. For those 13, time from first row to final install is 1.5 h median and 5.6 h p90. Rounds per component: median 2, max 5. The max is RUNNER R2 emergency close, with 5 rounds, all NONPASS, over 9.6 h.
- **14-round outlier:** PLATFORM_FILTER_LOCAL_CONTINUITY_OBSERVER, seq 3425–3586 (08-30; rounds A02–A09 visible in g04_rows.py). My component key splits it, so these rounds are lower bounds.
- **16-generation outlier:** not found in this pass. A GEN-number regex found nothing above GEN34.

## T5 Month (month_table.csv) — PROVEN regex counts
| Month | Rows | Verdicts | NONPASS % decided | VOID | FATAL-veto rows | Rollback rows | henry_action_required |
|---|---|---|---|---|---|---|---|
| Aug (03–31) | 3,694 | 544 | 59% | 23 | 0 | 34 | 18 |
| Sep | 5,456 | 450 | 30% | 14 | 36 | 6 | 51 |
| Oct (1–15) | 5,994 | 73 | 56% | 0 | 2 | 5 | 41 |

## Caveats
- Regex counts over free text with no verdict schema: order of magnitude only.
- Self-anchored record; graders are Henry's own seats; cold graders primed until 25 Sep (seq 7782).
- Ids change across rounds, so linking undercounts. "Rollback" means the row says so; effects not re-verified.
- Unchecked: 14904 and 15129 installed after linked NONPASS rows. NONPASS with 0 FATAL is allowed, so not a breach until read.

## Preregistration (for Henry to run or hand to a researcher)
**Question.** For code changes in this estate, does a cross-family grader produce fewer false accepts and false rejects than a same-family grader or deterministic checks alone, at what VOID rate, cost and delay?

**Units.** About 60 real change candidates, drawn in order from the work queue. Each candidate is frozen as a sealed packet holding the diff, the tests and a task statement.

**Arms.** Each packet goes to all three arms, blind to the others:
- **S:** a same-family grader, the same vendor as the builder.
- **X:** a cross-family grader.
- **D:** deterministic checks only: the test suite, mutants against preimage and candidate, lint, and the effect probe.
Arm order is randomised; the prompts and tool limits are identical, and graders get no builder memory.

**Ground truth.** It is fixed before grading by an outside referee, not a seat. The referee uses (1) planted defects in a random 30% of packets, seeded from a sealed list, and (2) a 14-day post-install effect check on paper (rollback, effect NONPASS or incident).
- **False accept:** PASS on a defective packet.
- **False reject:** NONPASS on a clean one.

**Outcomes.**
- Primary: false-accept rate.
- Secondary: false-reject rate, VOID rate, tokens and dollars per verdict, and wall-clock hours to verdict.

**Size.** 60 packets with 18 seeded defects. This can detect a gap of 30 points or more in false-accept rate (paired McNemar, α 0.05, power about 0.8); smaller gaps need about 150 packets.

**Win rule (fixed now).**
- X beats S if its false-accept rate is lower by 15 points or more with a false-reject rate no worse by more than 10 points.
- D is "good enough" if its false-accept rate is within 10 points of the best LLM arm at under 25% of the cost.
- Anything else is a null result, and it gets reported.

**Scoring.** The referee holds the defect key and scores sealed verdict files. Henry publishes the full table, nulls included.


## CORRECTION by Floki (2026-10-15T04:30:35Z): seq 14904 is not a FATAL-override
The seat flagged seq 14904 (RUNNER_STOPFILL_PRICE installed after A02–A05 NONPASS with FATALs and no PASS row). Read in full, the install row carries its own gate field: "Codex round 5 PASS-WITH-NOTES FATAL_COUNT 0 (A01-A04 NONPASS)", with the MATERIAL debt typed as SFP-D1. The fifth-round PASS lives inside the install row, not in a separate REVIEWED row, so a tie-by-id over review rows misses it. The law held: installed only at 0 FATAL. Method note for the preregistration: verdicts can be embedded in install rows; any future count must parse gate/verdict fields on install rows too, or the builder-claimed vs grader-confirmed ratio understates confirmations.
