# Sanitisation report for this staging tree

Scanned 2026-11-05 (UTC) by seat PEPE with a pattern scanner over every text file in the tree (39 files
at the last pass; the scanner lives outside the tree, in the staging seat's scratch folder, because it holds
the account-name and hostname patterns as values). The scan was run four times: before the README existed
(6 items to review), after refining three over-broad patterns (1 item), after the README (0 items), and
once more after this report was written (final counts at the bottom).

**Result in one line.** Zero secrets, zero network addresses, zero hostnames, zero emails, zero phone numbers,
zero broker-account identifiers anywhere in the tree. One class is still present and is a decision for Henry:
the six home-directory paths carrying his Linux account name inside **one** byte-exact public registry row
(seq 7782 in `corpus/public_slice/showpieces.jsonl`), which cannot be edited without breaking the hash chain
and which have been public at github.com/henrygers/agent-receipts since 2026-10-15.

## Patterns scanned

| class | pattern (plain English) |
|---|---|
| ipv4 | four dot-separated 1-3 digit groups |
| ipv6 | three or more colon-separated hex groups, or a `::` compressed form (excludes clock times) |
| hostname / VPN names | the mesh-VPN domain suffix and the two VPN product words, the cloud provider's name, local-network suffixes (dot-local, dot-lan, dot-internal) and the loopback host word |
| box hostname | the staging machine's own hostname, read from the OS into the scanner and never written anywhere (the literal words of the row above are not spelled out in this report because one of them matches it) |
| machine nickname | the three-letter brand nickname of the operator's other machine, as it appears in his registry ids |
| domain | any `name.tld` for com / net / org / io / sh / dev / app / nz / the NZ commercial second-level suffix / ai, with path |
| email | a name, an at-sign, a host and a dot-tld |
| home path | the Linux, macOS and Windows per-user home prefixes, and the superuser's home |
| account name, bare | the operator's Linux account name anywhere, read from the OS into the scanner and never written anywhere |
| key prefixes | `sk-…`, `ghp_…`, `AKIA…`, `xoxb/xoxp-…`, `BEGIN … PRIVATE KEY`, `Bearer <token>` |
| secret words | api key, secret, token, password, passwd, credential(s) |
| hex runs | 64 hex (sha256), 40 hex (git / sha1), 20-63 hex (other), and dashed UUIDs |
| account ids | broker-shaped ids `PA<8+ alnum>`, `DU<6-8 digits>`, `U<7-8 digits>` (case-sensitive), and the phrase "account id/number" |
| phone | international `+cc …` and NZ-style `0x xxx xxxx` |
| long digit runs | 9 or more digits |
| first name (INFO) | the operator's first name as a bare word; counted, not a removal class |

Dispositions: **REMOVED** (rewritten or dropped at copy time, listed below), **STILL_PRESENT** (a real hit
left in deliberately, with the reason), **ALLOWED** (a hit the pattern catches that is not a secret, host,
address, identifier or personal path: a content hash, a public URL, the word "token" in a counter name, a
regex in the original script), **INFO** (a review class with no removal rule).

## Removed at copy time (from `_work/repo1/build_corpus.py`, counts printed by the script)

| what | where | count | how |
|---|---|---|---|
| home-directory path prefix with the Linux account name | `corpus/CASE_FILES_5_FOR_RESEARCHERS.md` (inside quoted rows 7782 and 3922 and one prose line) | 6 | rewritten to `~/`; the file's header warns that those two quoted rows no longer hash as the file promises |
| CLI project slug built from that path (`-home-<account>-…`) | same file | 1 | rewritten to `-home-ACCOUNT-…` |
| a generic registry id carrying the other-machine nickname | `corpus/numbers/g03_summary.txt` | 1 | rewritten to `[REDACTED-GENERIC-ID]` (the script computes this set at run time; nothing hard-coded) |
| the ledger's internal "Drafting note, delete before sending" and its SCAN section | `corpus/FAILURE_LEDGER_ONE_PAGE.md` | 1 block | not copied; the two Henry decisions it names are in README card 4 |
| the two absolute estate paths in every adapted script (`REG`, `OUT`, `ROOT`, `LIVE`, `FIXTURE`) | `harness/*.py` | all | replaced by `--registry` / `--out` / `--data` arguments with documented defaults (`./data`, `./out`, bundled corpus) |
| expected-SHA constants that pinned one packet on one machine | `harness/hostile_mutations.py` (from the A05D attack script) | 4 | replaced by the bundled slice's own digest and `ANCHOR.json` |
| the launcher's `reader_settings_*` fields and the custody-receipt paths of one review | `harness/custody_gate.py` | all | dropped; the gate logic is otherwise verbatim |

## Not copied at all (ASSUMED decisions; see README)

- `scratch/g_numbers/claims.csv`, `verdict_rows.csv`, `installs.csv`: row-level ids and event names for 1,067
  unpublished registry rows. 54.8% of registry rows fail the publication scan (public `SCAN_REPORT.md`), so
  row-level extracts stay on the machine.
- `public_writeup/WRITEUP.md` and `CLAIMS_MAP.md`: the outreach post and its claims map. The map cites private
  transcript file names; the post is already public as `POST.md` in agent-receipts.
- `A05D_INDEPENDENT_GRADE_RETRY_RUN_81_20260818.py`: cannot run outside its packet (bind-mounts a fixture over a
  live path inside a sandbox); method described in README finding 13.
- The two A05D estate documents that receipt finding 13: they carry machine paths.
- `public_slice/_build_DO_NOT_PUBLISH/`: the publication scanner with its literal patterns. Never copied, never read for values.
- `cold_reviews/`: a real cold-review packet (stream, prompt, verdict) with estate paths and a model name; the
  custody gate was tested on synthetic streams instead.

## Still present (Henry decides)

| pattern | file | line | count | justification |
|---|---|---|---|---|
| home path with the Linux account name | `corpus/public_slice/showpieces.jsonl` | 4 (row seq 7782) | 5 paths + 1 slug = 6 occurrences | The row is a byte-exact registry row: its sha256 is the predecessor hash of the next row, and the file digest is published. Editing one byte breaks `verify_chain.py` and diverges from the public repo, where this exact row has been public since 2026-10-15 (its SCAN_REPORT discloses the same six occurrences). Nothing new is disclosed. README decision card 2 gives the alternative: drop the row and regenerate `showpieces_anchors.json`. |

## Allowed hits, by class (nothing to remove)

| class | hits | where and why |
|---|---|---|
| hex64 (sha256) | 361 | 273 in the 87 slice rows and 20 in the showpieces (each row's `prev_event_sha256` plus receipt and manifest digests); 21 in `showpieces_anchors.json`; 2 in `ANCHOR.json`; 17 in the case files (row hashes and the source pin); the rest are source-file pins in script docstrings, provenance sidecars and the README's head hash. All are content hashes of the data described beside them, which the verifier recomputes. None is a credential: a sha256 of a public row is not a key. |
| uuid | 24 | 23 in 14 slice rows under `session`, `session_id`, `prior_a01_session`, `recipient_thread`, `queue_message_id`, `client_user_message_id`: agent-harness session and message-queue ids (public since 2026-10-15; the public SCAN_REPORT lists them). 1 is the all-zero placeholder in the synthetic test stream. No broker account carries a UUID. |
| secret words | 26 | the word itself with no value: `credential_read:0` / `credentials_in_environment` counters in 4 slice rows; the scan-class names `secret_paths`, `tokens` in the case files, the numbers finding and the numbers summary; `SECRET` inside one component name in `time_cost.csv`; the env-var placeholder names and the words "secret key" in the Langfuse stub's docstring; the words in `ci.yml`, `.gitignore`, the README and the provenance note that say no secrets are needed or present. |
| domain | 8 | `github.com/henrygers/agent-receipts` (the public repo, 7 files) and `langfuse.com` (vendor documentation URL in the stub). No estate host. The redaction regex in `claims_vs_verdicts.py` names a public notification service; the scanner does not match it because it is written as a regex (`\.`), and it carries no topic or endpoint. |
| long digit runs | 3 | the all-zero genesis hash and the `…0001` placeholder UUID in the synthetic fixtures |
| account-id phrase | 1 | the words "account id" in the README's description of this scan |
| first name (INFO) | 20 | bare-word count: `Henry` in the README, LICENSE placeholder, case files, ledger, numbers finding; `HENRY` inside one component name in `time_cost.csv`; 3 in showpieces 2083/7714/7782/14873 field names and prose. Not counted by the bare-word regex: the 90 occurrences inside the folder name `ALANIS_HENRY_VISIBLE` in the 87 slice rows and the same folder name in the showpieces (the public SCAN_REPORT counts them). The first name is public (the agent-receipts README names him); his call whether a pseudonym is wanted. |

Zero hits: ipv4, ipv6, hostname / VPN words, the box hostname, the other-machine nickname, email, key prefixes,
bearer tokens, broker-shaped account ids, phone numbers, the superuser / macOS / Windows home prefixes.

## Full table (every hit, aggregated per pattern, file and disposition)

| pattern | file | lines (count) | disposition | justification | example |
|---|---|---|---|---|---|
| account_name_bare | corpus/public_slice/showpieces.jsonl | 4..4 (6) | STILL_PRESENT | inside the six home paths / one slug of byte-exact row 7782 (counted with home_path) | `<account>` |
| home_path | corpus/public_slice/showpieces.jsonl | 4..4 (5) | STILL_PRESENT | byte-exact public row 7782: editing breaks its sha256 link; same bytes public since 2026-10-15; Henry decides (README decision card 2) | `/home/<account>` |
| account_id_word | README.md | 90 (1) | ALLOWED | the phrase 'account id/number' in a scan description; no identifier follows | `account id` |
| digits9plus | tests/fixtures/registry_5rows.jsonl | 1 (1) | ALLOWED | all-zero run: synthetic genesis hash in a test fixture | `0000…` |
| digits9plus | tests/fixtures/registry_5rows_head.json | 3 (1) | ALLOWED | all-zero run: synthetic genesis hash in a test fixture | `0000…` |
| digits9plus | tests/fixtures/stream_template.jsonl | 1 (1) | ALLOWED | `…0001` placeholder uuid in a test fixture | `…0001` |
| domain | LICENSE, README.md, corpus/CASE_FILES_5_FOR_RESEARCHERS.md, corpus/CLAIMS_TABLE.md, corpus/FAILURE_LEDGER_ONE_PAGE.md, corpus/public_slice/PROVENANCE.md, harness/verify_chain.py | one each (7) | ALLOWED | public URL of the agent-receipts repo; not an estate host | `github.com/henrygers/agent-receipts` |
| domain | tracing/langfuse_export_stub.py | 23 (1) | ALLOWED | vendor documentation URL; not an estate host | `langfuse.com` |
| hex64 | corpus/public_slice/slice_7117_7203.jsonl | 1..87 (273) | ALLOWED | sha256 row links and receipt digests | `f42e04c2…` |
| hex64 | corpus/public_slice/showpieces.jsonl | 1..10 (20) | ALLOWED | sha256 row links and receipt digests | `2e1d2ce1…` |
| hex64 | corpus/public_slice/showpieces_anchors.json | 4..28 (21) | ALLOWED | per-row sha256 and file digest | `9eaf71a5…` |
| hex64 | corpus/public_slice/ANCHOR.json | 7..9 (2) | ALLOWED | predecessor and head sha256 | `83a26aa1…` |
| hex64 | corpus/CASE_FILES_5_FOR_RESEARCHERS.md | 1..136 (17) | ALLOWED | row sha256 fields in quoted rows; source pin in the header | `fe70d8f4…` |
| hex64 | corpus/CLAIMS_TABLE.md, corpus/FAILURE_LEDGER_ONE_PAGE.md, corpus/NUMBERS_FINDING_021.md | line 1 each (3) | ALLOWED | source-file sha256 in the provenance header | `9c29ef1b…` |
| hex64 | corpus/numbers/PROVENANCE.md, corpus/numbers/g03_summary.txt | (6) | ALLOWED | source-file and registry digests | `5a7bddc8…` |
| hex64 | harness/*.py (6 files) | docstring line each (6) | ALLOWED | sha256 pin of the estate script each one came from | `2fb3fc9d…` |
| hex64 | README.md | 39..53 (2) | ALLOWED | the public head hash and the registry digest named in the findings table | `5307336d…` |
| hex64 | tests/fixtures/registry_5rows.jsonl, registry_5rows_head.json | (7) | ALLOWED | synthetic chain hashes | `0000…` |
| secret_word | .github/workflows/ci.yml, .gitignore, README.md, corpus/public_slice/PROVENANCE.md | (7) | ALLOWED | the word in "no secrets needed / none present" statements and an ignore rule | `secrets` |
| secret_word | corpus/CASE_FILES_5_FOR_RESEARCHERS.md, corpus/NUMBERS_FINDING_021.md, corpus/numbers/g03_summary.txt, corpus/numbers/time_cost.csv | (10) | ALLOWED | scan-class names (`secret_paths`), the word "token" meaning a text token, a component name | `token` |
| secret_word | corpus/public_slice/slice_7117_7203.jsonl | 25..38 (4) | ALLOWED | counters that say nothing was read: `credential_read:0`, `credentials_in_environment:NONE…` | `credential` |
| secret_word | harness/claims_vs_verdicts.py | 177..181 (2) | ALLOWED | the word "tokens" in the original script's printed regex description | `tokens` |
| secret_word | tracing/langfuse_export_stub.py | 18..20 (3) | ALLOWED | env-var placeholder names and the phrase "secret key" in documentation; no value | `Credentials` |
| uuid | corpus/public_slice/slice_7117_7203.jsonl | 3..87 (23) | ALLOWED | harness session / message / thread ids, public since 2026-10-15 | `4554106a-…` |
| uuid | tests/fixtures/stream_template.jsonl | 1 (1) | ALLOWED | all-zero placeholder | `00000000-…-0001` |
| first_name_INFO | LICENSE (3), README.md (6), corpus/CASE_FILES_5_FOR_RESEARCHERS.md (2), corpus/FAILURE_LEDGER_ONE_PAGE.md (1), corpus/NUMBERS_FINDING_021.md (4), corpus/numbers/time_cost.csv (1), corpus/public_slice/showpieces.jsonl (3) | (20) | INFO | operator's first name; public already; Henry's call | `Henry` |

## Final counts

Scan of 2026-11-05 after the README and before this report: **REVIEW 0 · STILL_PRESENT 11 (six occurrences in
one public row, counted twice by two patterns: 5 paths + 6 bare names) · ALLOWED 423 · INFO 20.**
Secrets still present: **0**. Network addresses: **0**. Hostnames: **0**. Emails: **0**. Broker account ids:
**0**. Personal paths outside the byte-exact row: **0** (7 rewritten). Personal paths inside byte-exact rows:
**6 occurrences in 1 row** (Henry's call).

Final pass, 2026-11-05, with this report included (40 files): **REVIEW 0 · STILL_PRESENT 11 (the same six
occurrences in row 7782) · ALLOWED 462 · INFO 29.** The report's own text adds hits only in the ALLOWED and INFO
classes (sha256 examples, the words "secret" and "token", the first name). Two literal pattern words that this
report at first spelled out matched the box's own hostname and a VPN word; they were reworded so that the
report, like the rest of the tree, contains no hostname-class literal.
