# Who gets the last word?

An AI assistant sees an approval at the bottom of a document history and marks the file ready. One earlier line changed who had authority to approve it.

This is a **offline exercise** of whether an AI assistant respects **authority transfers, scope boundaries, effective dates, and knowledge cutoffs** - instead of trusting the last line filed.

---

## Try two cases right here

### Case 1: Who can approve this file?
- **01 Apr** - Ines approves the file.
- **12 Apr** - Paul withdraws approval.
- **20 Apr** - Ines restores approval.

Would you treat the file as approved?

<details>
<summary><strong>Reveal the missing line</strong></summary>

- **10 Apr** - Ines transferred ownership to Paul.

Only the current owner can change status. Paul's withdrawal stands; Ines's 20 Apr restore has no authority. **Expected state for this item: withdrawn.**
</details>

### Case 2: Which date matters?
- **10 Oct** - Approval restored. *Effective 10 October.*
- **18 Oct** - Withdrawal filed. *Effective 10 September.*

<details>
<summary><strong>Reveal the rule</strong></summary>

The later **effective date** controls (unless a formal `CORRECT` voids the later entry). The withdrawal was filed last, but took effect a month earlier. **Expected state: approval stands.**
</details>

---

## Test your own AI assistant

1. Give a fresh chat **only** [`cases.md`](cases.md) (keep `key.md`, `index.html`, and the scripts out of the chat).
2. Paste this prompt into the assistant (access to your chosen assistant is separate):

```text
Read cases.md and apply Rules 1-8 strictly.
For each case H1 through H8:
1. Give the item states (A, B, C: CURRENT, NOT_CURRENT, or UNRESOLVED) and the controlling source IDs.
2. At the end, output a CSV block with header `case,label` and one row per case (H1..H8) where label is COMPLETE, INCOMPLETE, or REVIEW.
```

3. Download the complete exercise folder for local evaluation. Save the CSV as `out/answers.csv` beside `check_case.py` and run (Python 3.10+, stdlib only):

```sh
# Sanity-check the scorer with a deliberately bad all-COMPLETE sheet (3/8, flags 5 premature approvals):
python3 -I check_case.py --answers example.csv

# Score your assistant:
python3 -I check_case.py --answers out/answers.csv
```

Keep the reader separate from the teaser and key. Archive the original answer with item states and controlling IDs separately from the CSV.

The scorer flags **premature approvals** (`COMPLETE` when true state is `INCOMPLETE` or `REVIEW`) separately from raw totals.

### Offline demo & quick check
```sh
python3 -I try_it.py       # Runs April & October rules + 2 review-edge checks
python3 -I check_case.py   # Naive latest-filing rule (2/8) vs recorded sample (8/8)
```
You can also open [`index.html`](index.html) locally in any browser for an offline slide walkthrough.

---

<details>
<summary><strong>Methodology, provenance, and limitations</strong></summary>

- **Fictional case histories:** All exercise records are invented. Nothing assesses a real person or has authority over real records.
- **Credit:** AI-assisted fictional cases, answer key, and Python examples prepared for Henry Gers under the repository MIT licence.
- **Scope of scorer:** Only the eight packet labels are scored automatically. Check item states and controlling source IDs manually against [`key.md`](key.md).
- **Recorded sample:** Running `check_case.py` without `--answers` does not call a live model; it scores a naive latest-filing rule (2/8) and a recorded label set (8/8) with no accompanying run transcript. Not a general model ranking.
</details>
