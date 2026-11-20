<!-- PROVENANCE: copied 2026-11-05 (UTC) by seat PEPE from <estate>/SEAT_FLOKI_.../public_slice/CLAIMS_TABLE.md (source dated 2026-10-15, source sha256 9c29ef1b30f9d0120eed7377075479f8ab5a30a8ff56b9bebd866c02ab9c2882). No redactions; text identical to the source. Identical to the file published at github.com/henrygers/agent-receipts on 2026-10-15. -->

# Claims table

These are the operator's 14 public claims about the record. Each one is mapped to the rows behind it and marked by whether those rows are in this package.

- **IN-SLICE**: the rows are in this package. Check it: `python3 -I verify.py`, then grep for the seq.
- **NOT-IN-SLICE**: the rows or documents are not published here. Take the claim on the operator's word until they are.

| # | Claim, in plain English | Rows | In package? | Check it |
|---|---|---|---|---|
| 1 | Since 22 August 2026 the record has 13,047 entries over 55 days, and every one verifies against its predecessor. | 2083–15129 (whole record) | NOT-IN-SLICE | This package verifies only its own 97 rows. |
| 2 | When the record froze in August, the recovery rewrote zero bytes and marked the links into the 13 frozen rows (2070–2082) as unverified instead of repairing them. | 2083 | IN-SLICE | run verify.py and grep seq 2083: `grep '"seq":2083,' showpieces.jsonl` (look for `historical_bytes_rewritten`, `2070-2082`, `predecessor_fields_2070_2082_verified`) |
| 3 | An audit by a different vendor's model caught the coordinator installing over a veto. The coordinator rolled back and logged that one of its own claims was false. | 14866, 14873, 14874 | IN-SLICE | run verify.py and grep seq 14866, 14873 and 14874 in showpieces.jsonl: `grep -e '"seq":14866,' -e '"seq":14873,' -e '"seq":14874,' showpieces.jsonl`. Look for `sole open FATAL is INHERITED` in 14866, `different vendor` and `ROLLBACK_021_FATAL_VETO` in 14873, and `claim it never fired was false` in 14874. The install was decided at 06:36Z and the rollback was decided at 07:12Z; the audit's own time is not in these rows. |
| 4 | The system found its "cold" reviewers were reading the builder's memory, and flagged 21 of 21 past verdicts. | 7782 | IN-SLICE | run verify.py and grep seq 7782: `grep '"seq":7782,' showpieces.jsonl` (look for `real_past_verdicts_tainted":21` and `21_OF_21_PAST_VERDICTS_TAINTED`) |
| 5 | A FATAL finding blocks installation, and 37 entries record such a veto. | 37 rows across the record | NOT-IN-SLICE | The count comes from the operator's own analysis; a plain recount can differ by method. The package shows instances: seq 7172 and 7197 in the slice; 15127–15128 (`"amendment_021":"no install until 0 FATAL"`), with the install at 15129; and 14873, where an install over a FATAL was reversed. |
| 6 | An interrupted grade counts as no verdict, never as a pass (17 cases). | 17 rows across the record | NOT-IN-SLICE | Related instance in the slice: seq 7143–7144, a stopped review with zero verdict bytes, recorded as unreviewed and unaccepted. |
| 7 | Builders don't grade their own work: 27 final reports say `self_grade:false`. | 27 rows across the record | NOT-IN-SLICE | The count comes from the operator's own analysis; a plain recount can differ by method. No package row carries a `self_grade` field. |
| 8 | The coordinator seat changed vendor four times without breaking the record, and refused to run two coordinators at once. | 14770, plus a refusal test file | NOT-IN-SLICE | Held back from this package. |
| 9 | An agent reverted its own change and wrote down why it was wrong. | 4551 | NOT-IN-SLICE | Not chosen for this package. |
| 10 | A passing review was retracted because two of its counts were off by one. | 3326 | IN-SLICE | run verify.py and grep seq 3326: `grep '"seq":3326,' showpieces.jsonl` (look for `7/7`, `6/6`, `10/10`, `11/11`) |
| 11 | One component went through 14 separate fresh-context reviews in nine hours. | 3425–3586 | NOT-IN-SLICE | That range failed the publication scan. |
| 12 | The operator's own audit says no trading desk is yet a proven end-to-end loop. | An audit document, not a registry row | NOT-IN-SLICE | Stated as a limit in README "Not proven". |
| 13 | Everything is paper, and no entry has authorised real capital. | Whole-record count | NOT-IN-SLICE | Whole-record claim, not checkable here. In this package, all 48 capital fields are 0 and no order or broker counter is above 0. |
| 14 | The weakness to check: findings outrun action. | The operator's internal analysis | NOT-IN-SLICE | Not checkable from rows. |

## Other rows in this package

| Rows | What they show | Check it |
|---|---|---|
| 7714 | A worker refuted the premise it was handed before building, then recorded the real defect. | run verify.py and grep seq 7714: `grep '"seq":7714,' showpieces.jsonl` |
| 15127–15129 | Review rounds 1–3 each found one FATAL. The fix was installed only after round 4 reported 0 FATAL. | run verify.py and grep seq 15129: `grep '"seq":15129,' showpieces.jsonl` |
| 7186, 7202 | A review result was declined because the model that answered was not the one requested. The run also overspent its cap. | run verify.py and grep seq 7186: `grep '"seq":7186,' slice_7117_7203.jsonl` |
