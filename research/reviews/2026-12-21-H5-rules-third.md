**Rules — revise. Code — revise.**  
**Rules SHA-256** `966e168bc05035e13b40b9ae204d15022ccec06c73b41f7ced6112b58db778b1`

# Task 13 · Independent review of H5, version three

**Rules.** Do not freeze these bytes. The same whole-text AA rate can give different verdicts. Agreement after shuffling cannot establish independence from order. The preregistration also leaves consequential random draws unspecified. Keep the panel, hypothesis as a limited screen, and all decision thresholds.

**Code.** Hold the real run independently. A first seed with no benchmark or samples can supply a final label. A partially saved first measurement need not freeze the design. Complete synthetic records did replay correctly, including the joint gate.

R refers to the supplied hypothesis, C to `rongolab/experiments/plain_rates.py`, T to `tests/test_plain_rates.py`. Line numbers refer to the checked bytes. All six supplied hashes matched before review and on recheck. The old rules blob at `98e86e1` matches task 9's `e978bf4aed5c9255ec7db5d6cc6b8cd4fdce66a16e1519bfa4a88eb91e718618`. I read the main checkout only. No real H5 measurements, new language texts, source edits, commits, switches, resets or pushes.

## Rules verdict

### Disposition of every required rules passage in [task 9](2026-12-21-H5-rules-second.md)

| Task 9 lines in the old rules | Status in version three |
|---|---|
| 39–54 | Solved differently in part, still open at R49–87. Verifiable medians replace informal counts. K2, marginal K3, chance in simple and the forecast are clearer. The strongest adverse historical comparison is missing. |
| 168 | Solved at R267. No numerical claim about the unrun matched test remains. |
| 23–24, 34–35 | Partly solved at R29–45. The syllable-order claim is gone. The replacement invariance claim and R227 overreach. |
| 63–65 | Solved at R96–101. H4b review acknowledged, one primary per code, both adverse flags. |
| 75–87 | Solved except local grouping and draw specification at R111–135, 146–158. Correct rounding, damage, pooling, boundaries, clipping and fail-stop rule. |
| 86–94, 113–115 | Solved differently in part. Separate local stream is better. Pairing, reuse and whole-script sampling are present. R146–155, 180–185 still allow different draws. |
| 96–97 | Solved differently at R141–144. Exact fallback with a conservative trigger is acceptable. Zero remains zero. |
| 103, 106 | Solved at R164–172. Correct veto names, strict signs, range caveat and influence checks. |
| 108, 119–121 | Partly solved at R174–195, 231–234. Same benchmark, exhaustive joint diagnostic and component intervals. The false-call rationale still assumes too much. |
| 131–135, 158–159 | Solved at R197–219, 256–258, 297 for labels, independent review and follow-up. The introduction and gate-failure interpretation still need qualification. |
| 139–144 | Solved differently in part at R171–172, 221–237. Core nulls, control contrasts, flags, scripts, skipped fields and paired reasons are specified. Resolve what constitutes the same result and which copies to use. |

### What changed since the commit

I compared the whole file with `98e86e1`. **No decision limit, selected text, cut, sample-size formula or script count changed.** Same unmasked ten tablets, three transcriptions, seven and nine primaries, four H4b extras, two nuclei with kana fixed, and same deferred panel. Same 1,000 draws, at least six windows of 250, percentiles, K inequalities, ten scripts, six successes, four true calls and zero false calls in each cell. Same registered seeds and review seed. The exact-sign trigger and 2,000 accuracy resamples are new computational settings. Neither changes a veto threshold. A separate line-shuffle stream changes later global permutations relative to the task 9 code even at the same seed.

The replacement rationale is substantially accurate. The old claim confused shuffling references with testing tablet order. The old specification allowed sampling and pairing differences. Additions beyond the requested corrections include the historical shuffled-tablet table, distances of medians, a more directional raw/clean expectation, the order-independence sentence, the numerical fallback boundary and a record of dirty package paths. The prior commitment to publish rules before writing code has disappeared. The old file was committed before the implementation reviewed in task 9, but this replacement has been developed alongside code. The distinction matters for a public record.

**Optional · R8–11** Replace “No test was run under the old rules” and “The two tables of changes below list everything” with “The previous implementation was tested on made-up data. No real H5 run is reported before this revision. The tables summarize the main changes. This revision and its implementation were reviewed together.” I can verify the synthetic work and the history, not prove that no private computation ever occurred. R292–293 correctly describes the four choices accepted in task 9.

### Recalculation from H4 only

I used the original runner's `replicates.json` in `results/20261220-160630-repetition`, `results/20261220-160640-repetition` and `results/20261220-163559-repetition` in the main checkout, in seed order. I used unmasked tablet rows and syllable rows, with original indices, no new sampling, cutting or permutation. Values below audit stored outputs and are not a new finding. H4 cites `results/20261220-152801-benchmark`, Test A distorted group accuracy with own language removed **0.78 [0.61, 0.92]**, chance **0.33**. H5 gate accuracy remains unknown.

For seed 0, medians and linear 2.5th and 97.5th percentiles of real and line-shuffled `rep1`, their draw-wise ratio, and stored real `rep1_excess` reproduce R55–69. Ratios use aligned draws before summarising. The last column gives shuffled medians for seeds 1 and 2.

| Version | Real | Line shuffle | Real / shuffle | Real / chance | Later shuffles |
|---|---|---|---|---|---|
| raw | .031 [.018, .056] | .028 [.014, .049] | 1.13 [.59, 2.04] | 5.16 [2.85, 8.24] | .029, .029 |
| clean | .032 [.018, .055] | .040 [.025, .059] | .82 [.43, 1.53] | 1.86 [1.00, 3.48] | .040, .040 |
| simple | .047 [.032, .066] | .065 [.048, .082] | .73 [.47, 1.07] | 1.03 [.68, 1.45] | .064, .064 |

Clean's chance-ratio lower endpoint rounds to 1.00 from above. All three **line-shuffle** ratio intervals include one. Seed-0 primary real/shuffle medians in R93 order round to .68, .66, .46, .25, .36, .64, .87. Only Tongan includes one [.61, 1.26]. The full nine/eleven reference ranges in R23–24 check out. Raw and clean shuffled medians fall inside the historical Polynesian range. Simple is above. The chant medians for Rapa Nui, Māori and Hawaiian move from .036, .028, .030 to .022, .018, .020. H4 drew per sample and allowed an undistorted script.

K1 table check, mean absolute distance **between medians** over the seven primary references, real / shuffled. The last column gives the different quantity most relevant to the veto, the **within-index mean gain** on those old samples, seed 0 median and interval.

| Version | Seed 0 | Seed 1 | Seed 2 | H4 paired gain, seed 0 |
|---|---|---|---|---|
| raw | .00707 / .02484 | .00690 / .02502 | .00695 / .02473 | .0168 [−.0165, .0266] |
| clean | .00723 / .02373 | .00710 / .02361 | .00709 / .02380 | .0161 [−.0160, .0264] |
| simple | .01671 / .01264 | .01627 / .01293 | .01625 / .01294 | −.0042 [−.0236, .0176] |

The printed distances and directions are right. At each **old H4** index I also averaged the seven differences in absolute distance, shuffled minus real, before taking percentiles. The lower endpoints in raw, clean and simple are respectively −.0160, −.0171, −.0242 in seed 1 and −.0187, −.0161, −.0233 in seed 2. Every interval spans zero. Even the historical shuffled-tablet analogue has a negative lower endpoint throughout. These are checks on the old arrays only. They do not predict the new tails. I have no evidence the author computed this pooled comparison earlier.

K2 checks out. Simple minus Samoan is .0037 [−.0145, .0272], .0037 [−.0150, .0257], .0035 [−.0155, .0244] in seed order. H5 reverses this sign. For K3 the seed-0 maximum other upper endpoint is Cusco Quechua .01254, against tablet lower endpoints .01782, .01792, .03152. The **paired** upper endpoints of other minus tablet are also all negative across the old seeds. Separate marginal endpoints alone would not prove that. H4 used mora for the positives, diphthong for the non-Japanese negatives, and kana. Neither full H5 cut is the old panel.

**Must change before the run · R49–53, 65–72, 81–87.** Replace “Those counts are not archived and may not be quoted”, “H4 points one way for each transcription”, “The second cut is new” and the basis for the forecast with the following. Retain the accurate tables. Otherwise readers could infer that the historical lower-bound test favoured raw and clean, and mistake a within-line null for the global one.

> The earlier exploratory summary was not archived separately. The H4 draws remain available. In raw, even shuffled negatives including Basque and Japanese had difference intervals spanning zero. No individual primary positive showed a clear gain there. The distances below compare medians. On the old indexed draws the interval for the average gain spans zero in every transcription and seed, including raw and clean. The old real negatives separate on the paired comparison. H4 mixed cuts across groups and shuffled within uninterrupted line pieces. H5 changes sampling and uses a global shuffle, including for the shuffled-tablet check. That diagnostic is informed by H4. Our expectation of greater difficulty in simple is exploratory and concerns the direction of the medians. No H5 outcome is fixed.

### Remaining rules edits

**Must change before the run · R29–34, 218, 226–228 and 280.** Replace “every language is cut into units in the same way”, “If not, it may not be used as an argument”, “and the same rate would get the same verdict” and “the result does not depend on the order of the signs” with the following consistent statement in the question, interpretation, diagnostic and change table.

> We test a common nucleus switch with language-specific spelling rules and Japanese fixed. We require positive average reference gain, compatibility with the positive range and strict ordering above all primary negatives. Failure limits the argument to the extent stated in the verdict definitions. Given a fixed library, identical target AA series at every paired index yield identical decisions. Equal whole-text rates need not. Compare the set of triggered rules separately in each cut for the observed and globally shuffled target. Report agreement in both sets as reproduction under this shuffle. Neither agreement nor disagreement establishes a mechanism, order independence, syllabic writing or ancestry.

A counterexample uses one line of single-sign words. Compare 251 a's, 250 copies of ba, 251 b's with 250 copies of aabb followed by ab. Same counts and 500 equal joins in 1,001 pairs. With the seed-0 raw stream and constant made-up positive (A,S) = (.50,.95) and negative A = .01 in both cuts, the first triggers K1 and the second clears all three. Conditional on gate passage the labels differ. Conversely, even severe rate changes can leave both targets vetoed. Global shuffling also changes line composition.

**Must change before the run · R127–135, 146–155, 180–185, 226–228, 231–234.** Replace “All window starts are drawn first, then one permutation for each pseudo-text in order”, “the same in both cuts” and “the shuffled copy of every known language” with the following operational specification. Two uniform samplers with and without an explicit uniform probability vector produced different starts in my fixture. Alternative script sharing can alter a sixth success and gate passage.

> Use decimal seed and script indices, codes and literal cuts in registered order, kana for Japanese and dash for absent fields. Draw starts from the ordered word-start array in one NumPy choice call of shape (draws, windows), with replacement and no probability vector. In draw order permute the row-major readable vector once and restore it in that order. Use text for primary and extra libraries, tablets with version and dash cut for the pooled target, and target for independent plain and fake queries. Plain queries keep word starts. Check bijections at fixed slots and mask. Use one script draw per seed, code and index with dash cut. Share only Distortion parameters. Use cipher with actual cut and index to realize the entire script separately, including frequent words, pairs, variants and damage. Keep kana identical. Exclude the target code everywhere in its fold, including relabellings. Average over the remaining positives. Count successes independently in each cut.
>
> For primary references and tablets only, use lines on the same windows, keyed like the corresponding source. Draw one random key per readable slot in row-major order and stably sort within window and original line, including visits across gaps or wraps. Never score across a wrap. For shuffled tablets use the global permutation of those very windows. For each known code use null with dash script to draw fresh plain windows and then globally permute them. Exclude that code. No fake or genre query null is required. Restart default_rng(0) in each accuracy cell. Resample fixed calls in panel order in one matrix per class, positives first. Report sensitivity, specificity and their mean with linear percentile intervals conditional on these folds.

This specifies the supplied implementation. Fresh known nulls and permuted original queries answer slightly different questions. R129 currently sounds as if every series gets local copies and R151–152 as if tablets use null too. Shared parameters alone do not fix realized conventions. Identical made-up cut inputs gave different realized meanings under C281–283. Pin the approved implementation, source checksums and runtime versions before measuring. Otherwise the first pair can agree on a changed preparation.

**Must change before the run · R189–191, 213–214.** Replace “K3 allows hardly more than one of the nine to be called at a time” and “the method could not recognise known languages” with “Zero false calls requires perfect observed specificity in each cell. Independent queries, especially distorted queries, allow multiple false calls. A failed gate means the method missed at least one registered requirement. No tablet comparison is validated for that seed.” A single false call can fail a gate with all positives detected. In a synthetic decision fixture all negative queries at .05 clear K1–K3 against positives (.05,.20) and remaining plain negatives at .01. There is no one-error bound.

**Optional · R38–41, 67–69, 119–120, 128–129, 191.** Replace the blanket statements about vowel joining, “With few types”, “Polynesian texts avoid repeats”, “long texts have narrower intervals”, “removes what lines have in common” and “narrows the range” with “Use the existing greedy nucleus and language-specific glide tables. Chance depends on the full frequency distribution. All seven seed-0 ratio medians are below one. Longer texts supply more windows above the floor, but heterogeneity also affects width. Global permutation randomizes allocation across lines as well as local order. Leaving out a unique extreme can narrow the range.” Equal type counts do not fix chance.

**Optional · R13–15, 157–158, 251–258.** Append “The first attempted real benchmark fixes the design even if interrupted. A failed gate skips the tablet and genre stages. A bad record invalidates the affected run and any pairing. Keep the original pair and report the independent seed separately, including differences.” This makes the handoff and failure boundary explicit. No new veto.

### Scope

No trained tablet split exists. P and G stand for the parallel groups. Whole-code exclusion avoids direct self-comparison but related languages, shared translations and repeated windows remain dependent. The positive and negative folds also have different group sizes. Recompute the whole gate under every assignment. The count rule implies balanced accuracy above the nominal chance level on passage, with no guarantee of transfer. Bootstrap intervals over fixed calls can collapse at perfect specificity. A made-up separation test establishes implementation sensitivity only. No real H5 benchmark has established power.

One chant against modern legal translations, unequal corpus lengths, OCR and edition cleaning, line definitions, damage, transcription and small samples all limit interpretation. The extra editions cannot be independent votes. Their exclusion makes tablet survival easier than adding two negative vetoes. Keep exceptions visible. A control matching the gain leaves that advantage null even if K3 clears. No mapping or passage parameter is optimized here. Retain the simpler comparator and shuffled flexibility penalty for any future fitted model. No retrospective inference about Test A.

## Code verdict

### Task 9's six implementation requirements

| Item | Check and disposition |
|---|---|
| Exact ties | Solved differently for the intended sizes. C186–217, 230–241, 364–380. Both orderings of the task 9 tie now kill K1 in scalar and assignment paths. With 25 values −.39 and 975 values .01, the exact lower sign is zero despite positive floating residue. Negating gives the corresponding upper tie. The sign fields are authoritative. |
| Completeness | Partly solved. C291–295 rejects a short fake list, C324–331 catches missing cells, C476–484 checks input keys, C534–536 stops on a broken invariant. Missing output records and consistently short arrays can escape. |
| Pairing | Partly solved. C442–468, 594–626 use explicit partners, compare prepared lines with boundaries, and separate injected inputs. Mismatched settings and wrong seeds are rejected. A final JSON alone is still trusted. |
| Benchmark | Solved for the registered commands. CLI 65–70, 108–113, 146–151, 168–172 and benchmark.py 239–242 route to the same C532–554 gate. C603–613 reads the saved gate before scoring. Loading inputs for hashes does not score tablets. A failure skips tablet and extra measurements. The shortened real path and freeze need changes below. |
| Gate records | Solved across the combined archive. C269–272, 487–546, 630–642 store M, D signs, K2 side, K3 names, rule overlaps, parameter lists, calls, accuracy components and samples. Successful script counts follow from empty veto lists per script. Exact replay requires both run folders. |
| Reports | Partly solved. C674–835 adds influence, diagnostics, prose controls, skips, gate accuracy and paired reasons. The second summary can hide a first-seed genre exception. Some wording still overstates what was shown. |

I checked the loader paths statically. C62–71 and 408–412 use the nucleus override, Japanese bypass, H4b flags and ordered default tablets. The genre override in `rongolab/corpus/genre.py` 268–280 preserves other spelling rules. C88–165 agreed with a separate position-by-position walk of short, damaged, multiword lines, repeated wraps, global permutations and local random keys. C174–179 checks the pair equality mask under relabelling of the library, sufficient for all fixed windows of the same plain text. It is not an end-to-end test of resegmentation. Script indexing, code exclusion, K2 strictness, K3 equality, equal-weight K1, joint per-script calls and joint relabelling agree with the intended design.

### Required code replacements

**Must change before the run · C457–468, 602–606, 618–626 and T657–665, 673–689.** Replace “if not (folder / `plain_rates.json`).exists()” as the completeness test and the direct return of `done["verdicts"]` and `done["reasons"]` with the following contract.

> Validate the exact non-seed configuration in both directions. Resolve the named benchmark and verify both provenance records, matching seed and configuration, gate record, reports and complete sample files. Require every registered cell, call and script. On passage require all tablet and genre arrays, comparisons, flags and reasons. On failure require the explicit skip state. Rebuild the calls and labels from the validated records and check their agreement with the saved summaries. Refuse missing, inconsistent or altered records before scoring or pairing. Bind the files together by digests or replay the summaries from the arrays. Apply the gate check also to the just-saved benchmark. Copy the full first-seed evidence in the positive pairing test and add negative tests deleting individual files and reversing a label.

The positive test itself copies **only** the tablet run. I loaded that copy with its benchmark absent. I also supplied a directory with just a config, “still open” labels and “gate failed” reasons in a single JSON file. C468 accepted it. This can produce spurious agreement or an undecided result without a reproducible first seed. Comparing C605's config alone does not establish passage.

**Must change before the run · C442–454.** Replace the selected `code = [...]` and reliance on the dirty path list for other files with “Hash sorted relative paths and bytes of all Python sources under rongolab, including CLI, benchmark dispatch, paths, results and package initializers. Record and check the approved source digest for real runs. Require a known clean package for the formal run, retaining the path list for diagnostics. Compare the complete non-seed manifest.” A simulated byte difference changed the identity for plain_rates.py and genre.py but left it unchanged for cli.py, benchmark.py and results.py. Two clean commits or the same dirty names can conceal different behavior, including how a gate is saved. Unrelated results dirt should not block a run.

**Must change before the run · C433–439, 537–542, 549–554, 597–601.** Replace `seen = …gate.json… or …plain_rates.json…` with “Create and check a durable design lock before the first real measurement. Treat an earlier real benchmark provenance record as binding even without its final JSON. Include standalone gates and retain the lock across worktrees used for verification. Ignore injected test runs only.” Replace `100 if quick else N_BOOT` and the unrestricted real override with “Refuse quick or nonregistered draw counts for real H5 before loading inputs. Reserve reduced fixtures for explicitly injected tests.” A simulated stopped benchmark with provenance and series accepted changed rules until I added gate.json. C540 writes the samples first. This leaves room to see data before the freeze. A shortened gate can also be presented as the registered benchmark. The normal full CLI path uses the correct count.

**Must change before the run · C244–251, 324–331, 476–484, 521–529, 565–591, 645–646.** Replace validation against the first cell or target shape alone with “At runner boundaries compare with the frozen code, genre, transcription, cut, arm, script and series lists and configured draw count. Require finite one-dimensional rates in [0,1], including global, local, genre and null outputs. Require eligible pairs before division. Reject invalid or missing arrays before decisions or serialization. Do not emit NaN.” Keep small helper fixtures parameterized. C476 protects normal complete input dictionaries. It does not validate the outputs. I got passage from C521 with every series one draw short of 1,000 and a missing negative null. C324 also accepted the same missing negative in all four cells. An injected NaN genre shuffle reached the output summaries. A genuinely pairless genre stopped via IndexError rather than silently clearing the flag. A lost negative can hide a false call, and missing diagnostics can make absence of evidence look like a clean comparison.

**Must change before the run · C468, 619–624, 771–783 and T657–665.** Replace the first-seed label/reason-only payload and final table cells with “For each seed carry the benchmark ID, four balanced accuracies and intervals, both adverse genre flags by cut or skipped, label and reasons. Place both sets beside the paired verdict and link their reports. Mark transcription dependence in the individual report as well when its labels differ.” Test with a first-seed-only Kalevala exception and a failed second gate. The current seed's table is good. The paired summary can show “still open” twice and no visible warning when only the first seed contradicts a cross-genre claim.

**Must change before the run · C704–705, 758–761, 786–793.** Replace “no advantage of the Polynesian texts over it” with “no gain advantage over this control established”. Replace “The rules use only the rate of the tablets” and “Do the results depend on the order of the signs?” with “Decisions use the paired series of sampled tablet rates. Do the same rules fire in each cut after global shuffling? Agreement does not establish order independence. Disagreement does not identify the cause.” Add “A gate failure leaves the tablet comparison unvalidated. Undecided means the registered seed labels differ.” Otherwise unresolved differences can read as equality and coincident vetoes as an order test. The comparison of rule sets in C786–787 is a reasonable definition to register.

### Archive, reports and optional safeguards

| Always reported, R223–237 | What the checked outputs support |
|---|---|
| AA, shuffled AA and D | C695–709, 798–825 show the named controls, primary library even on failure, shared tablet rates once, both cuts for references and extras, and D on passage. Genre rows have global AA and real D. No local genre copies. |
| Other shuffled texts | C582–584, 822–832 give global and local D for all nine. |
| Shuffled targets | C496–512, 525–529, 586, 738–749, 785–793 judge fresh shuffled known queries and global copies of the sampled tablets. Gate JSON holds full known-null details. No second gate is imposed. |
| Controls and K1 | C557–562, 695–709, 813–819 give control minus M with intervals and each positive's gain and omission. The latter applies to the seven contributors. |
| Gate | C719–750 gives calls, both hit rates, balanced accuracy, intervals, chance, assignment count, successes and overlap counts. Individual fake M, side and D witnesses require the referenced gate JSON. On its own the standalone benchmark Markdown lacks the library rate table. |
| Verdicts | C769–797 shows current accuracy, run, reasons, flags and skips. Both seed labels and reasons appear together. First-seed context is incomplete as detailed above. |

**Optional · C186–192, 215–217, 630–642.** Replace the unchecked denominator assumption in `Fraction(float(rate)).limit_denominator(10**6)` with “Assert at measurement that the maximum eligible count is at most one million, or store numerator and denominator arrays and use them directly.” With this bound the separation of distinct fractions exceeds binary64 rounding error by a wide margin. Beyond it, 1/1,000,001 reconstructs as 1/1,000,000. The archived source sizes give no reason to expect that failure on this panel. Use exact sign fields rather than the tiny nonzero float displayed by raw JSON at a tie.

**Optional · C425–430, 674–681, 719–750.** Replace the line-sliced porcelain path parsing with “Use Git's NUL-delimited status, handle rename paths and preserve unknown status. Describe hit rates as observed proportions with bootstrap intervals. Link the full gate record, archive and library table from both reports.” In a temporary repository the staged package file and untracked nested file appeared and the result file did not. Outside Git the helper returned unknown. This is useful provenance, confined to H5 configurations. It does not change every other lab runner. The tablet report's bare gate.json reference points to a sibling benchmark directory.

### Verification boundary

I ran the supplied H5 tests with the specified virtual environment from a temporary copy with no real data. **71 passed, 7 deselected** with `pytest -q`. I excluded five real-loader cases and two tests making Git commits. The exercised CLI tests used substituted made-up loaders or a stubbed runner. I did not run the unrestricted suite.

Independently of the implementation's decision functions I read the synthetic NPZ and JSON files, sorted draws and interpolated order statistics, rebuilt D, M, witnesses, all plain and fake calls and known shuffled calls, checked stratified intervals, and enumerated all 11,440 assignments jointly. I checked a passing pair, a stopped gate, a tablet veto and an adverse genre fixture. For measured cases I also replayed both tablet targets, shuffled comparisons, omissions, control contrasts, genre differences and the paired labels. The complete fixtures agreed. The separate tie probes exercise the exact branch. These checks establish that **intact** archives suffice for arithmetic replay under the denominator bound. They do not establish the integrity of an arbitrary partner, empirical H5 accuracy, or a real tablet result.

Only this review was added in the supplied Codex worktree at `2eb75e6`. No findings or run directories were created there.
