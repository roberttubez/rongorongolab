**Rules — confirm. Code — revise.**  
**Rules SHA-256** `912b00ce986acefdb30553df7159725e171567dcc1d08ea73d0a0a2e5b409bbd`  
**Checked code_sha256** `b60f2947d3c7bc3e14b6c097f65354b34c96e6f15de310b9303ffb7aa42ee99f`

# Task 17 · H5 changes since [task 13](2026-12-21-H5-rules-third.md)

**Publish the rules as supplied.** The adverse H4 comparison is accurate, the sampling decisions are fixed by the rules and specified implementation, and the conclusions are appropriately limited. No required edit to these bytes.

**Hold the real run.** The new replay protects the computed labels, but the paired report can link evidence giving the opposite answer. Also, the function that actually writes a benchmark can still save a shortened gate as real. Both are reproducible on invented text. Neither happened on the intact registered paths. Recheck the replacement package hash before use.

R denotes the supplied rules, C `rongolab/experiments/plain_rates.py`, T `tests/test_plain_rates.py`. I compared all three with the task 13 snapshots using unified diffs. The earlier rules hash matches the third review. I also compared R with the blob in `98e86e1`. The source checkout was read-only. The experiment checks below used temporary copies with no raw data. I opened no new language text and measured no real H5 rate.

## Rules

### Every required passage in the third review

| Task 13 lines | Disposition in this version |
|---|---|
| R49–53, 65–72, 81–87 | **Solved.** R55–60, 73–101 disclose prior inspection, different cuts and shuffles, all adverse intervals, negative controls and a post hoc median expectation. K3's historical direction is correct. |
| R29–34, 218, 226–228, 280 | **Solved.** R31–39, 121–123, 244–253, 260–265, 342 distinguish whole-text equality from sampled series. Agreement requires the same set of rules in each cut, without a causal or order-independence inference. The veto definitions govern use of the argument. |
| R127–135, 146–155, 180–185, 226–228, 231–234 | **Solved differently.** R125–150, 161–186, 205–229, 260–269 plus the pinned implementation specify the consequential draws, reuse, exclusion and per-cut calls. The prose alone leaves a few diagnostic and implementation details below. |
| R189–191, 213–214 | **Solved.** R220–225 and 247–250 correctly allow multiple false calls. Any one fails the gate. Failure means a registered requirement was missed and the tablet stage is skipped. Different labels yield undecided. |

**No change since `98e86e1` to a decision limit, text, cut, sample-size rule or script count.** Same unmasked A B C D E G N P R S in raw, clean and simple, seven positives, nine other primaries, four H4b extras, deferred panel, mora and diphthong with kana fixed. Still 1,000 draws of max(6, round(N/250)) windows of 250, same percentiles and K inequalities, ten scripts, six successes, at least four true calls and zero false calls in each cell. Seeds 0 and 1 decide, 2 reviews. The later exact-sign fallback and 2,000 accuracy resamples specify computation. Neither is a new veto. The separate local stream predates this revision.

Beyond the required edits, the author took up optional history, freeze and review wording, documented replay and manual code comparison, replaced the distance table with the gain table while retaining seed-0 distances in prose, and added the all-individual-gains statement. The new change log describes intended behavior. R345–349 need the implementation qualifications below. The prior history of private runs is the author's statement.

### Independent check of the historical numbers

I used only `replicates.json` from the H4 runner directories `results/20261220-160630-repetition`, `results/20261220-160640-repetition` and `results/20261220-163559-repetition` in seed order. H4's cited Test A benchmark in `results/20261220-152801-benchmark` gives distorted group accuracy with own language removed **0.78 [0.61, 0.92]**, chance **0.33**. H5's benchmark is unmeasured.

For each unmasked tablet draw I kept the same index in the primary syllable arrays, averaged |shuffled rep1 − tablet rep1| − |real rep1 − tablet rep1| over R107, then took linear percentiles across draws. These are checks of stored H4 output, with no H5 sampling. Each cell shows the median and central 95% interval.

| Version | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| raw | .01684 [−.01650, .02663] | .01730 [−.01596, .02691] | .01655 [−.01871, .02669] |
| clean | .01607 [−.01601, .02640] | .01567 [−.01705, .02613] | .01612 [−.01605, .02680] |
| simple | −.00417 [−.02359, .01758] | −.00311 [−.02423, .01753] | −.00338 [−.02330, .01693] |

All entries match R83–85 when rounded directly from the arrays. In particular the first lower endpoint is −.01649655. Every interval includes zero. No individual positive has a strictly positive lower endpoint in any cell. Every real negative has a strictly negative upper endpoint for reference minus tablet. The distances between seed-0 medians also reproduce R98–101.

For the shuffled negatives I took the same interval of shuffled reference minus real tablet, testing inclusion of zero before rounding. Let **S** mean `quz quy ayr arn gug eus jpn`.

| Version | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| raw | S | S | S |
| clean | S | S except eus | S except arn |
| simple | jpn | jpn | jpn |

Thus R88–90 is accurate. Finnish and Turkish never qualify. The two clean exceptions have upper endpoints about −.000244 and −.000165. Inclusion means unresolved difference. It cannot establish equality. H4's line-piece shuffles and mixed cuts cannot decide H5's global comparison.

### Draw table and remaining latitude

R161–186 matches C90–178, 286–299 and 522–545. I separately reconstructed named streams, walked readable slots and eligible edges, and compared the stored arrays on an invented seed-1 fixture. I checked primary, fresh null, plain target and script 7 for kana and a non-kana cut, a genre series, and a damaged wrapping tablet with both shuffles. All matched. I used the named Distortion and encipher routines for the synthetic writing step. C294 and C589 regenerate the same settings from the same name for each use. R184's “once” describes one distinct set, not the number of function calls.

Starts use one unweighted matrix call. Each global permutation uses the row-major readable vector. Local keys group repeated visits by original line within window, across damage, with no wrap pair. Tablets reuse the global copy across cuts. Known nulls get fresh windows. C318–321, 372–392 and 584 exclude the target even in relabellings and shuffled queries. Script successes count separately in each cut. With the same prepared input, reviewed source and versions I found no remaining alternative decision draw.

The following are **optional** clarifications for a companion note. I would keep the approved rules bytes unchanged.

| Exact passage | Replacement or reading |
|---|---|
| R31–32 “applied to every language” and “the Polynesian texts must do better” | “Switch the nucleus for non-Japanese languages, keep kana fixed, and require a positive lower limit for the group's average gain.” Individual gains need not all be positive. |
| R36–37 “because then the rate varies more from window to window” and R46–47 “The fewer and the more frequent the units are” | “Runs can change variation across windows. Chance depends on the entire frequency distribution.” Long runs need not increase variability and type count alone is insufficient. |
| R75 “Polynesian texts repeat less than their shuffled copies” and R93 “K3 is likely to be passed” | “All seven seed-0 ratio medians are below one, with Tongan unresolved. All historical real-negative difference intervals lie below zero. H5 passage remains conjectural.” The historical comparisons supply no probability of passing. |
| R142–143 “removes the local order as well as what a line's units have in common” | “Randomizes order and allocation to lines conditional on the sampled inventory and fixed mask.” A shuffle can preserve features by chance. |
| R180–181 “sorted by their numbers” | “Use default float64 keys, ascending, ties in reading order.” C148 uses stable lexicographic sorting. Reversing the order or changing precision can change a local diagnostic. |
| R186 “but not its signs” and R211–212 “The run checks this” | “Realize each non-kana cut separately using the named encipher routine. Kana repeats exactly. Check the fixed pair mask under a bijection of readable types.” C184 uses a fresh default_rng(0) permutation in first-occurrence ID order. Another bijection changes no equality. Reimplementing cipher tie order, RNG consumption or preprocessing instead of using the pinned routines can change the gate. |
| R221–224 “partly independent” and “have a harder task” | “Target samples use separate streams. Calls share references. Leaving out an extreme can narrow the range and make the task harder.” |
| R267–268 “2,000 resamples of languages within each group” | “In each cell restart default_rng(0), then call choice on the fixed positive correctness vector with shape (2000,7), then the negative vector with (2000,9), replacement, no p, averaging rows.” C345–353 does this. Interleaving groups, transposing draws or supplying uniform probabilities can change intervals. With six correct negatives first, explicit uniform probabilities changed the synthetic upper endpoint from .89167 to .88889. Calls and labels do not use these intervals. |

The version and preparation caveat matters across implementations. R292–300 pins the program and checks pairing. Reuse the first run's input digest, source checksums and runtime versions for independent replication too. My temporary environment used Python 3.13.18, NumPy 2.5.5 and pykakasi 2.3.0.

### Limits of the test

No tablet model is fitted or split. P and G represent the parallel groups. Whole-code exclusion removes direct self-comparison. Related languages, shared modern translations, a single primary chant, small unequal corpora, overlapping windows, line conventions, damage and transcription remain confounded. Additional editions are diagnostics. Both adverse genre flags matter. A control as good on gain leaves that advantage null even if K3 clears. Relabelling is descriptive and the fixed-call bootstrap can collapse at perfect specificity. Bijections preserve AA. No mapping is selected for a better fit and no new model flexibility was added. Synthetic separation checks show the implementation can respond to an engineered difference. Empirical H5 sensitivity and transfer to tablets remain unknown.

## Code

### Six requirements from task 13

| Item | Disposition and adversarial checks |
|---|---|
| 1. Complete partner and fresh gate | **Partly solved.** C613–661, 709–711. Removing each of the eight files individually stopped pairing. So did a truncated NPZ, wrong provenance seed, changed call, reversed JSON verdict, erased adverse flag and replacing the raw AA vector with ones. Reversing the fresh gate's pass bit stopped read_gate. A complete failed gate paired without tablet samples. The linked reports are still unchecked. |
| 2. Entire package and identity | **Solved differently** on the registered paths. C436–469, 480–484, 655–657. I independently hashed relative names and contents. Separate byte changes in cli.py, experiments/benchmark.py, results.py, the package initializer and corpus/genre.py each changed the digest. Extra configuration keys on either side fail. Dirty and unknown package states failed in both command paths. Manual approval comparison is acceptable as discussed below. |
| 3. Freeze and full run | **Solved differently for the freeze, open at the benchmark writer.** C444–450, 472–485, 593–610, 708. With a made-up loader I interrupted measurement on entry, leaving only benchmark provenance. Changed rules then stopped both paths. Quick and counts −1, 1, 999 and 1,001 were refused. Zero defaults to 1,000. The lower-level writer can still publish a short benchmark locally. |
| 4. Complete series | **Solved for generated rates.** C99–105, 126–129, 504–569. Missing plain, fake, local or null series, a shortened fake, all tablet arrays short together and a NaN genre value failed. Empty, all-separated and damage-separated inputs stopped. Validation is after storage and before decision. A partial NPZ can remain without a verdict. |
| 5. Paired evidence | **Solved** at C693–702, 717–721, 858–887. The paired fixture shows both labels, reasons, flags by cut, gate IDs, four accuracies with intervals per seed and report links. I also combined synthetic summaries for a first-only Kalevala exception and a failed second gate. The row retained the warning, showed skipped for the other and read undecided. This was a rendering test. Individual and final transcription warnings appear where expected. |
| 6. Interpretation | **Solved** at C792, 846–850, 890–902, 923. The report qualifies gain, compares veto sets by cut, rules out an independence inference and distinguishes gate failure from label disagreement. |

### Required code changes

**Must change before the run · C613–618, 628–634, 658–661 and T734–771.** Replace the report part of `if not (run / name).exists():` and the unconditional return after replay with this requirement.

> Require regular, readable reports. After replay, render the benchmark report from the checked configuration and reconstructed gate using the same renderer as the writer. Render the unpaired first report from the checked gate, benchmark name and reconstructed assessment with final set to null. Compare each with its on-disk text before accepting the partner. Refuse a different or missing report. Require the named first run to be unpaired, or independently verify any attached final section. Test empty and label-reversed reports and an invented final section.

I replaced “still open” with “not evidence” in the first report, emptied it in a separate test and replaced the gate report with “Gate failed” in another. All three partners were accepted. An invented top-level final verdict also passed. C623 checks only keys returned by the replay. The computed pair remained correct, but C866–868 links directly to the contrary evidence. A reader checking the primary report could conclude that the match was vetoed or the gate failed when neither happened. The unmodified first report regenerated exactly from its JSON and gate. This needs no new statistical test.

**Must change before the run · C593–605, especially `run = new_run(f"benchmark-plain-rates-seed{config['seed']}", config)`.** Replace trust in the caller's configuration at this saving boundary with the following.

> Before any benchmark directory or latest pointer is created, validate the inputs. For a record marked real, require the registered draw count, clean known package, committed design matching earlier real provenance, and a freshly computed identity matching the supplied inputs and configuration. Share this validation with prepare. Only explicitly made-up records may use fixture counts. Test the saving function directly with a short count, unknown or dirty package and changed design.

With invented inputs and a configuration from identity marked real, I called the writer directly with 19 draws and unknown Git state. It wrote a benchmark, report and latest pointer without the made-up warning. C599–600 checks against the supplied count itself. This is a callable route to a saved apparent validation on too few draws. The registered CLI rejects it, and the resulting record cannot pair with a full regular run. The risk is citing this standalone gate as the registered benchmark or inadvertently fixing the design with an unregistered run. Pure measurement helpers can stay parameterized.

### Intentional omissions and optional safeguards

* **Optional · C444–450, R13–17, 351–353.** I agree that a second local lock buys little. Read “no real run starts if the file differs” as “the runner checks earlier real provenance available in this checkout. Carry the first provenance, including interrupted attempts, or check the published full hash before measuring in another checkout.” My empty-results simulation accepted a different design at preparation. Without continuity a later design could be mistaken for the original. R298–301 separately requires identical hashes for clean verification. The design obligation is global even though discovery is local.
* **Optional · C765–768, R295–297.** Manual approval is adequate. Replace both `[:16]` slices with full digests and “Values are medians” with “Rate and difference summaries are medians. Gate hit rates are observed proportions and balanced accuracy is their mean.” Compare the full code hash from the package **before** running and with provenance afterwards. A clean checkout alone can contain an unreviewed change common to both seeds. A report currently shows only a prefix.
* **Optional · C126–129, 195–198, 726–729.** Replace the unguarded denominator assumption in `limit_denominator(10**6)` with “Assert at most one million eligible pairs per draw, or preserve integer counts for exact replay.” I accept deferral for this panel. Beyond the reconstruction bound an exact tie can acquire the wrong sign. There is no evidence of that here.
* **Optional · C439–441.** Replace `sorted(line[3:] for line in got.stdout.splitlines())` with “Parse NUL-delimited porcelain including both rename paths.” Quoting may misidentify a dirty path. A nonempty status already blocks a real command, so no demonstrated label consequence.
* **Optional · C553, 559–561, 617, 623–625, 639, 708.** Replace the permissive checks with “Require unique real floating-point series, check required provenance fields, insist on exactly the stage's output keys and no tablet outputs on failure, and default the draw count only when omitted.” A complex vector passed the range check alone. A configuration-only provenance file, a failed record with extraneous tablet summaries and a reordered local tablet vector passed partner checking. The latter keeps all its reported percentiles. If byte integrity is required, bind the NPZ and provenance by digests. Replay establishes agreement with the summaries, not authenticity of every sample. None of these probes changed a computed decision.

### Regression and verification boundary

I compared the task 13 and current runners on identical invented inputs at **83 draws**, independently of the reported 120-draw comparison. I used the strong fixture with a new clean target, a tiny damaged wrapping simple target and an adverse diphthong-only genre replacement. For seeds 0 and 1, all 480 benchmark and 25 tablet/genre arrays per seed were elementwise identical. Both versions left raw open and vetoed clean and simple. The final labels agreed. A separate same-inventory, no-avoidance fixture failed the gate in both versions, with all 480 series equal and no tablet measurement. Gate records, calls, assignments, rates, comparisons, flags, vetoes and reasons matched after excluding provenance and run names and comparing the new paired format by final labels. These checks cover these fixtures only.

I ran `pytest -q` on the temporary H5 copy with the supplied virtual environment. **83 passed, 7 deselected.** I excluded five real-loader cases and two tests that create Git commits. No unrestricted suite, real H5 benchmark or real H5 tablet result. Only this review was added to the supplied worktree at `2eb75e6`. No commit, push, switch or reset.
