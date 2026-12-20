# Temporal-Authority Regression Reproducer

Four minimal, zero-dependency synthetic checks for AI memory and knowledge-graph systems. Motivated by recurring agent-memory issues such as `getzep/graphiti#2315` (cross-entity edge invalidation) and `mem0ai/mem0#7782` (typed source-kind provenance).

*All records are invented. These links are motivation only — this fixture demonstrates the regression mechanisms locally and makes no claim of testing or reproducing upstream codebases.*

---

## Controls vs. Reference (4 checks)

- **`SharedKeyNaiveStore` (0/4):** Deliberately flawed shared-key recency control — demonstrates cross-entity contamination.
- **`EntityKeyedNaiveStore` (1/4):** Passing current-state isolation control — isolates Entity A from Entity B at current time, but fails historical point-in-time queries, source-authority transfers, and bi-temporal backdating.
- **`BiTemporalAuthorityStore` (4/4):** Entity-scoped, authority-checked, bi-temporal reference store.

1. **Current-state entity isolation (`current_entity_isolation`):** At `12:00`, Entity A and B are approved; at `13:00`, only B is withdrawn. Ask at `13:30`: A = `APPROVED`, B = `WITHDRAWN` (with A/B swap symmetry).
2. **Historical point-in-time query (`historical_point_in_time`):** Same log, queried as of `12:30` (known at `13:30`): both A and B must still be `APPROVED`.
3. **Source-authority & ownership transfer (`source_authority_and_transfer`):** Owner approves X at `09:00`; assistant files a prose note saying "withdraw X" at `10:00`; owner transfers authority at `11:00`; old owner tries to withdraw at `12:00`. X remains `APPROVED`.
4. **Bi-temporal backdating (`bitemporal_backdate_and_cutoff`):** Approval effective `10 Oct`; backdated withdrawal filed `18 Oct` effective `10 Sep`. Query on `20 Oct` stays `APPROVED`; query with knowledge cutoff `15 Oct` does not see the `18 Oct` filing.

---

## Run locally (Python 3.10+, standard library only)

```sh
python3 -IB repro_cases.py
python3 -IB repro_cases.py --json
python3 -IB test_repro_cases.py
```

**Credit:** AI-assisted fictional regression fixtures prepared for Henry Gers by Hannibal and reviewed by Pepe, under the repository MIT licence.
