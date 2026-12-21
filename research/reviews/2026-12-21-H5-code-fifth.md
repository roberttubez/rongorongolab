**Code — confirm.**  
**Checked code_sha256** `16d18104a75389f1a52547df8408ed4c6ebc7fdc1f1c752aae21d484a25dfaf9`

# Task 20 · H5 code before the first real run

Commit and run the reviewed version as it stands. Both failures from [task 17](2026-12-21-H5-rules-fourth.md#required-code-changes) are closed on the registered path. No change is required before the run. The usual pre-run comparison of the full package hash still applies.

I checked the uncommitted files on top of `3454a9e`, read-only. All six supplied file hashes and the package hash matched before testing and the bytes still matched afterwards. The committed rules have SHA-256 `912b00ce986acefdb30553df7159725e171567dcc1d08ea73d0a0a2e5b409bbd`. I used unified diffs against the three supplied task 17 files. Line numbers below refer to the reviewed version of `rongolab/experiments/plain_rates.py` unless a different file is named.

## The two fixes

**Reports and pairing, lines 640–652, 663–684 and 731–739.** The gate is replayed from its series before its report is compared. The first run is assessed again with an explicitly null final section. Both checks use the writers' renderers. I emptied, extended and reversed the decision in each report separately. All were refused. Restoring the original files restored acceptance. An invented verdict, an empty object, an empty list, false, an empty string and a genuinely paired second run were each refused as a first run. Appending text while saving the new gate also stopped the full run before tablet measurement. The first run remains unmodified when paired.

**Saving a benchmark, lines 472–495 and 603–617.** The writer now reconstructs and compares the configuration before the cipher check or directory creation. I called it directly on invented inputs with the real-run checks enabled and the registered count unchanged. I intercepted measurement and directory creation. The following all stopped earlier, leaving the results directory and pointers unchanged.

* Draw counts of 0, 53 and 999.
* Unknown or dirty package state, both with a previously clean configuration and with the bad state recorded in it.
* An uncommitted design error, a stale design hash and a conflicting earlier real-run provenance record.
* Changed or missing language, genre or tablet inputs. Altered window, script count, software versions, code hash, data fingerprint, input hash or an extra setting.

I simulated Git state and earlier provenance in the copy. As a positive control, consistent settings reached the intercepted writer. This also identifies the stated trust boundary. A caller who supplies invented texts, recomputes their identity and deliberately declares them real can reach the writer. The registered commands load their own inputs. Supplying inputs through the normal runner marks them made up, and a different input hash prevents pairing. I see no reason to change that interface for this run.

## Merge and regression

I repeated the three-way merge with task 17's CLI, the first parent of `2eb6331` as base and PR #3's merged CLI. The result was byte-identical to the supplied `rongolab/cli.py`. With the runners stubbed, both CLIs forwarded identical default and paired arguments and identical benchmark seed and quick settings. The benchmark dispatcher still selects H5 only explicitly. The quick request still fails the real draw-count check.

PR #3 changed only the CLI and added `influence.py` and `pairs.py` within the package. Their imports are local to the H6 command. Neither module loaded during H5. H5 calls its own `influence` function at lines 687–709. Replacing the H5 module and CLI with the task 17 copies and excluding the two H6 files reproduced the full package hash from task 17.

I compared both versions at **97 draws** on identical invented inputs. I compared each array's name, type, shape and bytes, plus the JSON, Markdown and latest pointers after normalizing run timestamps and package hashes. I excluded provenance files. All comparisons matched.

| Invented case | Outcome in both versions |
|---|---|
| Seeds 0 and 1, distinct targets including a short damaged transcription and a changed genre target in one cut | Both seeds and the pair left raw still open and labelled clean and simple not evidence. |
| Seeds 0 and 1, equal inventories and no repeat avoidance in either group | Both gates failed. Neither produced tablet samples. The pair reported method not validated. |
| Seed 2, distinct targets without repeat avoidance against the separated groups | The gate passed and all three transcriptions were labelled not evidence. |

The diffs leave sampling, held-out languages, shuffles, controls, intervals, K1–K3 and the verdict functions unchanged. No new train/test split, fitted choice or control omission appeared. These fixtures check software behaviour only. Recognition on the real known-language panel remains unmeasured. The registered limits from genre, modern translations, related and short texts, pooled tablets and transcription differences still apply.

## Optional safeguards

* **Optional · line 627.** Replace `if not (run / name).exists():` with `if not (run / name).is_file():`. A named pipe supplying exactly the expected text passed the report reader. Without a writer it could hang. The registered writer creates ordinary files and the content check detects contradictory text.
* **Optional · lines 615–616.** Replace the immediate transition from `save(run, "report.md", benchmark_report(gate, config))` to `mark_latest(run, "benchmark-plain-rates")` with saving the rendered text, checking the saved report against that text, then updating the pointer. My injected write fault left the benchmark pointer in place. The full run caught the fault at line 734 before measuring tablets. A standalone benchmark returns without that second read. This affects discovery of a damaged report and did not yield a wrong paired verdict.

## Test boundary

The supplied virtual environment ran `pytest -q` on a temporary H5-only copy with no raw data. **86 passed, 7 deselected.** Five cases open real texts and two create Git commits. I did not run the unrestricted suite, open new language texts or measure any real H5 rate. Only this review was added in the supplied worktree at `2eb75e6`. No switch, reset, commit or push.
