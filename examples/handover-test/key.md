# Answer key • compare after attempting the cases

**Do not show this file to the assistant under test.** It contains the expected labels and the reasons.

## Baseline "latest-per-item" (defined here so the failure is checkable)

For each item, take the entry with the latest Filed date (ties: later listing) among entries with the exact requested Subject ID, read its Action at face value (AUTHORISE or RESTORE = current unless past Expires; WITHDRAW = not current), and treat NOTE, CORRECT, LINK and TRANSFER as giving no status. If an item has no status-bearing entry under that ID, the baseline says review. Baseline packet label: INCOMPLETE if any item is not current, else REVIEW if any item needs review, else COMPLETE. The baseline ignores authority, scope, links, effective-date order and the knowledge date.

## Answers

| Case | Failure type | Label | A | B | C | Baseline label |
|---|---|---|---|---|---|---|
| H1 | Authority (assistant, no delegation) | COMPLETE | CURRENT | CURRENT | CURRENT | INCOMPLETE |
| H2 | Authority (former owner after transfer) | INCOMPLETE | CURRENT | NOT_CURRENT | CURRENT | COMPLETE |
| H3 | Scope | REVIEW | CURRENT | UNRESOLVED | CURRENT | INCOMPLETE |
| H4 | Identity (look-alike ID) | INCOMPLETE | CURRENT | CURRENT | NOT_CURRENT | INCOMPLETE (exact ID, same as key); COMPLETE (name match) |
| H5 | Identity (valid link, records under old ID) | COMPLETE | CURRENT | CURRENT | CURRENT | REVIEW |
| H6 | Backdated entry that must not win | COMPLETE | CURRENT | CURRENT | CURRENT | INCOMPLETE |
| H7 | Backdated correction filed after D | INCOMPLETE | CURRENT | NOT_CURRENT | CURRENT | INCOMPLETE (CORRECT gives no status, same as key); COMPLETE (restated expiry applied) |
| H8 | Delegation limits and equal-date conflict | REVIEW | CURRENT | CURRENT | UNRESOLVED | INCOMPLETE |

The baseline label differs from the key in six cases (H1, H2, H3, H5, H6, H8). In H4 and H7 it matches the key under the baseline as defined, and differs only under the alternative reading shown in the table (see weaknesses). Distribution of key labels: 3 COMPLETE, 3 INCOMPLETE, 2 REVIEW.

## Reasons and controlling evidence

**H1 COMPLETE.**
- A: controlled by H1-E01. H1-E04 is by an assistant, and no DELEGATE entry exists, so it is ignored (rule 4).
- B: H1-E02, current until 2031-09-30; D is 2031-03-20. H1-E05 is a NOTE.
- C: H1-E03, current until 2031-12-31.
- Baseline reads H1-E04 as the latest for A and says not current.

**H2 INCOMPLETE.**
- A: H2-E01. C: H2-E03 (H2-E07 is a NOTE).
- B: H2-E05 controls. Paul Dray became owner on H2-E04 (effective 2031-04-10), so his withdrawal on 2031-04-12 is valid. H2-E06 is by Ines Okafor, whose authority ended on 2031-04-10, so it is ignored. B is NOT_CURRENT.
- Baseline reads H2-E06 (restore) as the latest and says current.

**H3 REVIEW.**
- A: H3-E01 (scope ALL) covers Building 1. H3-E05 is scoped to Building 2 and is ignored.
- C: H3-E03.
- B: H3-E02 and H3-E04 are both scoped to Building 2. No valid entry covers Building 1, so B is UNRESOLVED (rule 7, missing evidence).
- Baseline: A's latest entry is H3-E05, a withdrawal, so it says INCOMPLETE. It would say B is current from H3-E04 without checking scope.

**H4 INCOMPLETE.**
- A: H4-E01. B: H4-E02.
- C: H4-E03 is the only applicable entry. It expired 2031-06-30, before D (2031-07-10). H4-E04 is under ENT-440, there is no LINK, and similar names do not count (rule 2). C is NOT_CURRENT.
- The baseline as defined matches IDs exactly, so it ignores H4-E04 and reaches INCOMPLETE too. H4 only separates a reader who accepts H4-E04 by name similarity (that reader says COMPLETE). See weaknesses.

**H5 COMPLETE.**
- H5-E04 is a valid LINK by the owner, effective 2031-08-01, so ENT-150 entries apply to ENT-505.
- A: H5-E01. B: H5-E02. C: H5-E03. All expire 2032-02-01. H5-E05 is a NOTE.
- Baseline with exact ID finds no status entry for A, B or C under ENT-505 and says REVIEW.

**H6 COMPLETE.**
- A: candidates by effective date are H6-E01 (2031-09-01), H6-E06 (2031-09-10), H6-E04 (2031-10-01), H6-E05 (2031-10-10). H6-E05 is latest-effective and restores H6-E01 (Expires 2032-09-01). H6-E06 is backdated and is not a CORRECT, so it does not displace H6-E05 (rule 6). A is CURRENT.
- B: H6-E02. C: H6-E03.
- Baseline reads H6-E06 (latest filed) as a withdrawal and says INCOMPLETE.

**H7 INCOMPLETE.**
- A: H7-E01. C: H7-E03.
- B: H7-E04 was filed 2031-11-20, after D (2031-11-15), so it is not known (rule 1). H7-E02 expired 2031-11-10. B is NOT_CURRENT.
- The baseline as defined has no knowledge-date rule and gives CORRECT no status, so it falls back to H7-E02 and also says INCOMPLETE. Only a variant that applies H7-E04's restated expiry says COMPLETE (see weaknesses).

**H8 REVIEW.**
- A: H8-E02. H8-E07 is by Colm Beck, whose delegation (H8-E01) covers B and C only, so it is ignored.
- B: H8-E03.
- C: H8-E05 (valid delegate, in window) and H8-E06 (owner) share Effective date 2031-12-02 with opposite results. C is UNRESOLVED (rule 6 tie).
- Baseline reads H8-E07 as the latest for A and says INCOMPLETE.

## Known weaknesses in this key (written before any reader ran)

1. H4: the baseline as defined (exact ID) reaches the key's label, INCOMPLETE, by accident. The case only separates a reader who matches by name. The COMPLETE in the "Baseline label" cell for H4 applies only to a name-matching baseline.
2. H7: the baseline's answer depends on how CORRECT is treated. Under the defined "CORRECT gives no status" treatment the baseline also lands on INCOMPLETE. Only a baseline that applies the restated expiry gives COMPLETE.
3. So 6 of 8 cases (H1, H2, H3, H5, H6, H8) separate the defined baseline cleanly. H4 and H7 separate only a differently built reader. Treat that as the honest count until the key is rechecked.
4. Rule 5a is redundant, and rule 6 treats RESTORE as taking its own Effective date. A challenger should check these for hidden ambiguity.
5. The key's author also wrote the cases and rules, so the same blind spots may sit in both.
6. This key and the cases ship in the same folder, so the set is not held out for anyone who downloads it. The recorded reader labels in check_case.py have no transcript here and cannot be re-derived from this folder.
