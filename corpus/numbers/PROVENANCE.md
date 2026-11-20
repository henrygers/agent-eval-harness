# Provenance of corpus/numbers/

Copied 2026-11-05 (UTC) by seat PEPE from `<estate>/SEAT_FLOKI_.../scratch/g_numbers/` (all dated 2026-10-15).
These are the aggregate outputs of `g03_numbers.py` (now `harness/claims_vs_verdicts.py`) over the operator's full
registry at that date: 15,144 rows, registry sha256 `5a7bddc8ba6a595536ac89da73f29f9a22a4466fc354e0b4ae737bf7960aa40d`.
The full registry is not published, so these numbers cannot be recomputed from this repo; see README.

CSV files carry no header comment because it would break parsing; this file is their provenance.

| file | source sha256 | what it is |
|---|---|---|
| family_table.csv | c28f850f2091e50ed83b453d5f5d92e99c528f25d71e2660ef0afbb9f68d492b | verdict counts by builder family x grader family (aggregates only) |
| month_table.csv | 3ddb1991866c9e4c08f028c4805667d1a0c0bc729e7b109ae1b3ad4f1b8e74dc | rows, verdicts, VOID, FATAL-veto, rollback and install counts by month |
| time_cost.csv | d5066b69ff7b0200fdfe4f2a6223c3a95eb5b89f556ac4df36ee064853948e4e | per installed component: first row, final install, hours, verdict rounds (component names only) |
| g03_summary.txt | (header line in file) | the script's printed summary, with the regexes it used |

NOT copied (ASSUMED decision, see README): claims.csv, verdict_rows.csv, installs.csv. They hold row-level ids and
event names for 1,067 unpublished registry rows; 54.8% of registry rows fail the publication scan (SCAN_REPORT, 2026-10-15),
so row-level extracts stay on the box until a row-by-row scan says otherwise.
