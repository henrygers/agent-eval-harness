# corpus/ : the failure corpus

Every file here carries its provenance: markdown and text files in a one-line header at the top,
the byte-exact slice files and the CSVs in a sidecar `PROVENANCE.md` beside them.

| path | what | rows cited can be checked with |
|---|---|---|
| `FAILURE_LEDGER_ONE_PAGE.md` | eight kinds of failure after the gate was built, one row each, with receipts | `grep '"seq":2083,' public_slice/showpieces.jsonl` etc. |
| `CASE_FILES_5_FOR_RESEARCHERS.md` | five case files: claimed, graded by, effect check, voided, later; verbatim rows (two with home paths rewritten, see its header) | public rows: `harness/verify_chain.py`; others: on request from the operator |
| `NUMBERS_FINDING_021.md` | the two numbers the record supports (builder-claimed vs grader-confirmed; VOID rate), the one it does not (cross-family beats same-family), and a preregistered trial | `harness/claims_vs_verdicts.py` (method); full registry not published |
| `CLAIMS_TABLE.md` | the operator's 14 public claims mapped to rows, IN-SLICE or NOT-IN-SLICE | `python3 -I harness/verify_chain.py` then grep the seq |
| `public_slice/` | 97 verbatim hash-chained rows and their anchors (public since 2026-10-15) | `python3 -I harness/verify_chain.py --data corpus/public_slice` |
| `numbers/` | aggregate CSV tables and the printed summary from the numbers script over the full registry (2026-10-15) | `numbers/PROVENANCE.md` |
