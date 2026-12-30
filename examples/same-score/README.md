# Same score, different answers

Would you replace the original grades with the new ones? Both runs scored **50%**. Here are the two questions, with A as the correct answer for each.

| Question | Original answer | Answer used in the new run |
| --- | --- | --- |
| 1 | A | B |
| 2 | B | A |

<details>
<summary><strong>Check the decision</strong></summary>

**Keep the originals and review both cases.** One right answer became wrong and one wrong answer became right. The changes cancel out in the headline score. In this example a follow-up asked for an alternative answer. The second grading used that later reply.

</details>

This small Python tool compares two sets of single-choice grades by identity. It flags changed answers even when both are wrong. It can also spot a question missing from **both** files if you supply the original plan.

## Try it in a terminal

Use Python 3.12 and the standard library. From this directory, run each example separately. No API key, install or model call is needed.

```sh
python3 -IB compare.py examples/marks.jsonl examples/last.jsonl --expected examples/planned.jsonl
```

Expect **REVIEW** (exit 1), two paired questions, one gain and one loss. The second file reverses row order on purpose. Look for the sample IDs `lost` and `gained` in the output.

Now compare a file to itself.

```sh
python3 -IB compare.py examples/truncated.jsonl examples/truncated.jsonl
```

Expect **MATCH** (exit 0). One visible record agrees. Can you tell which question is missing? Try again with the independent plan.

```sh
python3 -IB compare.py examples/truncated.jsonl examples/truncated.jsonl --expected examples/planned.jsonl
```

Expect **HOLD** (exit 2). There is one pair out of two planned questions. Both exports omitted `gained`. A missing grade stays unknown and does not enter the pass rate.

## Use your own exports

Save each export as UTF-8 JSON Lines, one object per line. Use a stable identifier for each sample, repeat number (`epoch`), grading method (`scorer`) and configuration (`instance`). Preserve option meanings across runs. Never infer IDs from row order.

```json
{"sample":"q01","epoch":1,"scorer":"mc","instance":"strict","choice":"A","grade":1}
```

The plan takes just the four identity fields. Build it independently before the run.

```json
{"sample":"q01","epoch":1,"scorer":"mc","instance":"strict"}
```

- Use exactly the fields shown. Epochs are positive integers. Grades are the integers 1 or 0. The remaining values are case-sensitive strings matching `[A-Za-z0-9][A-Za-z0-9_.-]*`.
- **MATCH** means all supplied pairs agree. Without a plan, shared omissions are invisible. **REVIEW** means a choice or grade changed. **HOLD** takes precedence if there are gaps, duplicates, invalid data, unexpected identities or no usable pairs.
- Each valid pair counts once. Inspect the per-instance totals before comparing overall rates. A key missing on both sides is listed separately under `coverage.absent_both` when a valid plan is supplied.
- Add `--json` for a machine-readable report. Usage errors also exit 2 and file errors exit 3, with diagnostics on standard error and no report. Keep the report local if its labels or IDs are sensitive.

This tool loads the exports into memory. It compares recorded choices and grades. It cannot decide which grade is correct, recover a lost response or read native Inspect logs.

## Check the examples

Run `python3 -IB -m unittest discover -s . -v` for 20 tests. To explore a case where the wrong answer changes from B to C, compare `examples/before.jsonl` and `examples/after.jsonl`. The grade stays zero.

The opening example illustrates a [two-turn grading test](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6877#issuecomment-8124424741). A [separate contributor reported a saved-log experiment](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6877#issuecomment-8148730819). All records here are fictional.

Developed for Henry Gers with AI assistance. [MIT licence](../../LICENSE).
