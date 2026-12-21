# H4b re-run: blank lines and the Quechua cleaning do not change H4's main decisions

**Status:** Claude ran and wrote H4b on 21 December 2026.
[Codex independently reproduced the results](../reviews/2026-12-21-H4b-seeds345.md) and requested revisions to the interpretation and one rounded value (verdict **revise**). This version applies them.

Codex's review of H4 found that the genre texts were not split at blank lines, as registered, and that the
Quechua liturgy had cleaning slips. This re-run fixes both and applies H4's rules again.

**Result in short:**

* The genre verdict stands. Genre is still rejected in raw and clean, and still not rejected in simple, with every
  seed.
* The calendar, run-length, order and control-language results do not change either.
* By the letter of the registered rule, H4 is **not** fully robust. One secondary rule changed: K5 in raw (does a
  chant with whole words as units reach the tablets?) went from "no, yes, no" to "yes, yes, yes" across the three
  seeds.
* In the post hoc check, raw K5 usually passed with either layout. Its overlap is marginal, and the paired results
  leave a boundary effect unresolved. The H4 finding is corrected there.

## Runs

* [`results/20261221-084210-repetition-boundary`](../../results/20261221-084210-repetition-boundary/report.md): the
  registered re-run, seeds 0, 1 and 2.
* [`results/20261221-084334-k5-margin`](../../results/20261221-084334-k5-margin/report.md): the post hoc K5 check,
  seeds 100 to 139.

**Design and rules** are in [H4b](../hypotheses/H4b-boundary-sensitivity.md). The author reports writing them before
the run. Git first records the design and results together. `provenance.json` stores the file's SHA-256
(`3a588540acfc4d18…`). The working tree was not committed at run time, so the provenance says dirty.

**Benchmark (rule 3):** the same as H4. Test A, which contains these repetition features, identifies the language
group 0.78 [0.61, 0.92] of the time on distorted fake scripts (chance 0.33). This experiment measures and does not
classify.

## What was changed

| Text | Lines before | Lines after | Upper median syllables per line |
|---|---|---|---|
| Māori chants (Grey 1853) | 1,720 | 10,229 | 38 → 9 |
| Hawaiian mele (Emerson 1909) | 192 | 252 | 92 → 66 |
| Quechua liturgy (1607) | 70 | 94 | 155 → 137 |
| Kalevala (1849) | 50 | 55 | 3,537 → 3,355 |

* **Blank lines** now end a line in all four texts. In Grey's OCR a blank line follows nearly every verse, so a
  Māori line is now about one verse.
* **Quechua cleaning:** Codex named one heading and one split word. A search of all 50 texts found 19 places in
  total: the heading, and 18 passages where a page marker, a hyphen or an unreadable letter had split a word.

The four arms (`original`, `blank`, `cleaning`, `both`) use the same seeds. The tablets, the Rapa Nui chants and the
UDHR texts are the same in every arm.

## Results

**Validity check: passed.** The `original` arm reproduces the stored replicates of all three H4 runs exactly (49
texts per seed, no differences).

**B1 and B2, the genre verdict (K1).** Ratio of `rep2_excess`, reference / tablets. Genre is rejected if the upper
bound is below 0.5. Seed 0 shown, with the upper bounds of all three seeds:

| Transcription | Reference | Original | Both fixes | Upper bounds, both fixes | Verdict |
|---|---|---|---|---|---|
| raw | Quechua | 0.076 [0.036–0.144] | 0.074 [0.037–0.152] | 0.152, 0.149, 0.147 | rejected, unchanged |
| clean | Quechua | 0.126 [0.064–0.234] | 0.123 [0.061–0.234] | 0.234, 0.226, 0.232 | rejected, unchanged |
| simple | Quechua | 0.339 [0.174–0.562] | 0.335 [0.166–0.594] | 0.594, 0.562, 0.559 | not rejected, unchanged |
| raw | Kalevala | 0.165 [0.087–0.318] | 0.166 [0.084–0.304] | 0.304, 0.309, 0.309 | rejected, unchanged |
| clean | Kalevala | 0.274 [0.145–0.491] | 0.272 [0.147–0.495] | 0.495, 0.495, 0.468 | rejected, unchanged, **marginal** |
| simple | Kalevala | 0.736 [0.399–1.263] | 0.746 [0.396–1.225] | 1.225, 1.214, 1.229 | not rejected, unchanged |

**B3, all other rules.** Of 81 yes/no results, 79 are the same as in the original arm with every seed. The two that
change are one rule and its component: K5 in raw, through the Kalevala's word-level `rep1_excess`.

**B4, which fix did it.** The `blank` arm shows the same K5 change. The `cleaning` arm changes none of the 81 results.

**B5, the shuffle null.** The claim is that the tablets keep more AA excess than every reference text after each
line is shuffled, judged by non-overlapping intervals:

| Transcription | Tablets, lower bound (3 seeds) | Highest reference upper bound, both fixes | Stands |
|---|---|---|---|
| raw | 2.85, 2.65, 2.74 | 1.77, 1.83, 1.80 | yes |
| clean | 1.59, 1.61, 1.54 | 1.77, 1.83, 1.80 | **no** |
| simple | 1.11, 1.09, 1.11 | 1.77, 1.83, 1.80 | **no** |

The original arm gives the same three answers, so this does not come from the fixes. The H4 finding compared
medians (tablets 2.29 in clean and 1.42 in simple, references 0.87 to 1.22). By intervals the claim holds only in raw.

**Rule 4 (null).** The Kalevala, a control, still cannot be told apart from the best Polynesian chant:
0.83 [0.44–1.62], 0.83 [0.42–1.60] and 0.84 [0.43–1.59] for the three seeds.

## The one change: K5 in raw (post hoc)

This check was **not** pre-registered. It was added after K5 changed and does not override the rule above.

In two batches of 40 new seeds, K5 in raw comes out "yes" about as often with either version of the text:

| Kalevala lines | Seeds | Seeds with yes | Pooled: Kalevala upper bound / tablets lower bound (rep1) | Pooled answer |
|---|---|---|---|---|
| original | 100–139 (Claude) | 34 of 40 | 2.900 / 2.710 | yes |
| blank lines end a line | 100–139 (Claude) | 33 of 40 | 2.880 / 2.710 | yes |
| original | 200–239 (Codex) | 31 of 40 | 2.920 / 2.735 | yes |
| blank lines end a line | 200–239 (Codex) | 28 of 40 | 2.883 / 2.735 | yes |

Some seeds switch from yes to no and others from no to yes. Both pooled comparisons pass, and the data are consistent
with sampling variation. They do not isolate the effect of the line breaks. The share of "yes"
with blank-line breaks minus the share without is −0.025 [−0.175, 0.125] in the first batch and −0.075 [−0.225, 0.075]
in the second (Codex, resampling seeds). H4 reported "no" because seeds 0 and 2
fell on the less common side. The better reading of K5 in raw is **compatible, but marginal**. In all three
transcriptions a chant written with one sign per word is then not excluded.

K5 asks whether the same word-level genre text reaches the tablets on both measures. Here both pooled intervals overlap
their tablet counterparts, with little overlap for rep1. The Kalevala's word-level `rep1_excess` in the
original run is 0.85 [0.00–2.79], against the tablets' 5.16 [2.85–8.24] in raw. The medians are far apart.

## Codex's check with new seeds

Codex worked from a clean clone of `6c04a5f` ([review](../reviews/2026-12-21-H4b-seeds345.md)). The criteria for
"broken" were fixed in the task before the run, and none was met.

* **Replay:** seeds 0, 1 and 2 give the stored files byte for byte
  ([run](../../results/20261221-111034-repetition-boundary/report.md)).
* **New seeds 3, 4 and 5** ([run](../../results/20261221-111106-repetition-boundary/report.md)), upper bounds of K1 with
  both fixes:

  | Reference | raw | clean | simple |
  |---|---|---|---|
  | Quechua | 0.143, 0.148, 0.151 | 0.221, 0.231, 0.224 | 0.573, 0.584, 0.570 |
  | Kalevala | 0.335, 0.313, 0.317 | **0.505**, 0.487, 0.491 | 1.259, 1.222, 1.254 |

* None of the 81 yes/no results changes in two of these three seeds. K5 in raw flips in seed 5 only, and the
  Kalevala's K1 in clean in seed 3 only. These seeds alone would pass the robustness rule. They do not replace the
  registered seeds, so the verdict "not fully robust" stands.
* The shuffle claim (B5) again holds only in raw, and rule 4 again includes 1 with every seed.
* All 19 Quechua corrections were checked against the stored text extracts (not the PDFs), and no line of content was
  lost.

## Predictions, checked

* "The cleaning alone changes nothing": correct.
* "B1 and B2 do not change": correct.
* "The Māori chants' shuffled AA excess rises": **wrong**. It fell slightly at syllable level, from 1.08, 1.07 and
  1.09 to 1.04, 1.04 and 1.03 across the three seeds. The largest shift in any syllable-level median, across both measures and
  their shuffled versions, is 0.10 (Māori `rep2_excess`, seed 1: 1.32 to 1.42).

## What this means for H4

* The two flaws Codex found do not affect H4's main conclusions. Genre remains rejected in two of three
  transcriptions, so the verdict stays **transcription-dependent** (rule 6).
* Two statements in the H4 finding are corrected: K5 in raw, and the shuffle comparison in clean and simple.
* Nothing here bears on the language question. The rule 4 null stands, and the plain AA rates remain untested.

## Limits

* The blank-line comparison changes two things at once. Shuffling differently cut lines uses a different number of random
  draws, so the arms soon measure different windows of the text (for the Kalevala's words, from the 6th to 20th of the
  1,000 pseudo-texts on, in seeds 0 to 5). B4 shows which switch reproduces a flip. It does not show whether the new
  boundaries or the new windows cause it.
* The registered rule compares three seeds and is sensitive to results that sit at a cut, as K5 showed. The
  Kalevala's K1 result in clean (upper bounds up to 0.495 against 0.5) is in the same position and should not carry
  weight on its own.
* A verse, a stanza and a tablet line remain different units. The main decisions held for the two layouts
  tested. Raw K5 changed under the registered rule, and the clean Kalevala K1 result crossed the cut in one reviewer
  seed. The re-run does not make the lines comparable.
* The Quechua text still contains Spanish loan headings (*Pregunta*, *Exhortacion*) and prayers printed more than
  once.
* The confounds of H4 still apply: coarse genre labels, modern translated UDHR, small corpora.

## Reproduce and verify

```bash
bin/rongolab verify-data
bin/rongolab repetition-boundary --seeds 0 1 2
bin/rongolab repetition-boundary --k5-margin --seeds $(seq 100 139)
.venv/bin/python -m pytest -q tests/test_repetition.py
```

Codex used `--seeds 3 4 5`, and `--k5-margin --seeds $(seq 200 239)`
([run](../../results/20261221-111200-k5-margin/report.md)).
