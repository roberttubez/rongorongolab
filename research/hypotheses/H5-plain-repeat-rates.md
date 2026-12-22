# H5: can the tablets' plain AA rate be used as an argument for a Polynesian-type language?

**Status:** rules, fourth version. Written by Claude on 21 December 2026. Codex reviewed the first version (orchestrator
task 4), the second (task 9) and the third (task 13), each time with the verdict "revise". These rules and their code
were revised together. The code has been tested on made-up text only, and no run on real texts has been made. Codex's
check of this version is recorded in its own review and not here, so that this file stays exactly as it was checked.

**This version replaces the one in commit `98e86e1`**, which stays in the history as it was. That version was committed
before its code was written. It was replaced because it claimed too much: K1 shuffles the known texts but never the
tablets, so H5 cannot show anything about the order of the signs. It also left room for different answers in sampling,
exact ties and the pairing of seeds. The tables of changes below summarise the main points.

**Freeze.** Until the first run on real texts this file can change only through a new commit that says why. The first
run fixes it, even if that run is interrupted: the file's SHA-256 (`design_sha256`) is saved before anything is
measured. No run starts if this file has uncommitted changes, and no real run starts if the file differs from the one an
earlier real run used. A real run also needs committed code and the full number of samples. There is no short version of
the gate. Later changes go into the finding.

**Observation (from H4, seen after its run).** The plain AA rate is how often a sign is followed by itself, not
divided by chance.

| Texts | AA rate, medians (H4, seed 0) |
|---|---|
| Tablets: raw, clean, simple | 0.031, 0.032, 0.047 |
| Nine Polynesian texts | 0.013–0.043 |
| Eleven other texts | 0.001–0.009 |

In raw and clean the tablets lie inside the Polynesian range. In simple the median is just above it. All other texts
are lower.

**Question.** Does this match survive when (1) the same switch for neighbouring vowels is applied to every language and
(2) the Polynesian texts must do better than shuffled copies of themselves? Each language keeps its own spelling rules.
If the match fails, its use as an argument is limited as the verdicts below say.

**What H5 cannot show.** The rules compare paired series of sampled rates and use nothing else about the tablets. Two
texts with the same overall rate can still get different verdicts, for example if one has long runs, because then the
rate varies more from window to window. A shuffled text can get the same verdict as the original or another one. None of
this shows what causes the repeats. H5 therefore says nothing about the order of the signs, about whether signs are
syllables, or about language family.

**Why the match could be a side effect:**

* **(a) Units.** `rongolab/corpus/languages.py` starts a new unit at every vowel in the Polynesian texts. In the
  South American texts, Finnish, Basque and Turkish it joins two equal vowels, or a vowel and a following glide,
  into one unit. These are spelling rules and need not match real vowel length.
* **(b) Few, frequent units.** The fewer and the more frequent the units are, the more often one follows itself by
  chance. A shuffled text shows how much.
* **(c) Small inventories in general.** Any language with few, open syllables might do the same.

H5 looks at (a) and (b). For (c) it would need languages nobody has looked at yet, which is left to a later test (last
section).

## What is already known

H4 was the discovery. Claude also looked through its stored samples before choosing these rules. That first look was not
archived, but the samples are, and what they show is listed here. H4 used shorter samples (six windows). It cut the
Polynesian texts like `mora` below and the others like `diphthong`, except Japanese, so neither cut of H5 is H4's
panel. It shuffled only inside unbroken pieces of a line, while H5's rules use a shuffle across the whole sample. The
numbers below come from the stored runs `20261220-160630-repetition` (seed 0), `20261220-160640-repetition` (seed 1)
and `20261220-163559-repetition` (seed 2). None of them decides H5.

* **For the tablets, H4 found no clear difference between the real and the shuffled rate.** Real rate divided by the
  rate after shuffling within lines, seed 0: raw 1.13 [0.59, 2.04], clean 0.82 [0.43, 1.53], simple 0.73 [0.47,
  1.07]. All three include 1.
* **The tablets' own shuffled rate was seen before this revision.** AA, median and interval, shuffled as in H4:

  | Tablets | As written, seed 0 | Shuffled, seed 0 | Shuffled, medians of seeds 1 and 2 |
  |---|---|---|---|
  | raw | 0.031 [0.018, 0.056] | 0.028 [0.014, 0.049] | 0.029, 0.029 |
  | clean | 0.032 [0.018, 0.055] | 0.040 [0.025, 0.059] | 0.040, 0.040 |
  | simple | 0.047 [0.032, 0.066] | 0.065 [0.048, 0.082] | 0.064, 0.064 |

  In raw and clean the shuffled medians also lie inside the Polynesian range above. In simple the shuffled median is
  above it. The check with shuffled tablets (see "Always reported") is therefore not blind. No rule uses it.
* **Polynesian texts repeat less than their shuffled copies.** The median ratio is below 1 for all seven, 0.25 to
  0.87. Only Tongan's interval includes 1. Divided by chance, the tablets are at 5.16 [2.85, 8.24] in raw, 1.86
  [1.00, 3.48] in clean and 1.03 [0.68, 1.45] in simple. An equal plain rate can therefore have different causes.
* **K1** is not decided. The average gain (M below), worked out from H4's paired samples, has an interval that includes
  0 in every transcription and seed. No single Polynesian text has an interval above 0 in any of them.

  | Tablets | Seed 0 | Seed 1 | Seed 2 |
  |---|---|---|---|
  | raw | 0.017 [−0.016, 0.027] | 0.017 [−0.016, 0.027] | 0.017 [−0.019, 0.027] |
  | clean | 0.016 [−0.016, 0.026] | 0.016 [−0.017, 0.026] | 0.016 [−0.016, 0.027] |
  | simple | −0.004 [−0.024, 0.018] | −0.003 [−0.024, 0.018] | −0.003 [−0.023, 0.017] |

  With intervals like these, all three transcriptions would meet K1. H5's samples are longer, which can narrow them.
* **Shuffled texts of other languages fit too.** In raw and clean, the shuffled copies of six or seven of the nine other
  texts have a difference from the tablets that includes 0, among them Japanese in every seed and Basque in most. In
  simple only Japanese does.
* **K2** is not decided either. In simple the tablets are highest, but tablets minus Samoan is 0.0037 [−0.0145,
  0.0272], so H4's own samples would not count as clearly outside.
* **K3** is likely to be passed. For the nine other texts as written, the paired difference from the tablets is below 0
  in every transcription and seed.
* **The gate** is open. Fake scripts lowered the rate of the three Polynesian chants from about 0.03 to about 0.02 in
  H4, but only one of the three is in H5's panel and H4 drew its scripts differently.

**Expected:** simple is the hardest case. The medians in H4 point that way: there, the shuffled copies of the Polynesian
texts are on average closer to the tablets (0.013) than the real texts (0.017), while in raw and clean the real texts
are closer (0.007 against 0.025 and 0.024). This is a remark about medians, made after seeing H4. It is not a prediction
that raw or clean will pass, and no outcome of H5 is fixed by it.

## Texts

* **Tablets:** default subset `A B C D E G N P R S`, unmasked, in `raw`, `clean` and `simple`, in the loader's order.
  Of the parallel texts, P stands for H, P and Q, and G stands for G and K.
* **Polynesian (7):** `rap` (chants), `mri`, `tah`, `haw`, `rar`, `smo`, `ton`.
* **Other (9):** `quz`, `quy`, `ayr`, `arn`, `gug`, and the controls Finnish `fin`, Basque `eus`, Turkish `tur` and
  Japanese `jpn`. All except `rap` are UDHR translations.
* **The four genre texts of H4** (`mri_chant`, `haw_chant`, `quz_ritual`, `fin_chant`, in H4b's `both` version) are
  reported and never enter a rule. Codex has since reviewed H4b (task 7, main decisions reproduced), so lack of
  review is no longer the reason. The reason is that each language counts once. This choice helps H5 to stay open:
  with these texts in K3, two more could end it. So for every transcription, seed and cut the report flags beside the
  verdict whether the **Quechua liturgy** or the **Kalevala** reaches the tablets (upper limit of D is 0 or more). If
  one does, nobody may claim that the tablets differ from the other languages in every genre.

The panel is fixed for all seeds and for the review.

## Method

**Two cuts.** Every text is cut twice from the same cleaned words, changing only `LangSpec.nucleus`: `mora` (every
vowel starts a unit) and `diphthong` (equal vowels, or vowel plus glide, are joined). Each language keeps its own
vowels, glides, digraphs and spelling rules. Japanese stays in kana and the tablets stay as they are.

**Samples.** 1,000 pseudo-texts per text and cut.

* N is the number of units after cutting or enciphering, damaged signs included. A pseudo-text has
  `max(6, round(N/250))` windows of 250 consecutive units. Python's `round` takes exact halves to the even number.
* Each window starts at the first unit of a word. All words of the text are equally likely, drawn with replacement.
  In the tablets and the fake scripts every sign is a word. The window's last word may be cut off.
* Windows may overlap, and wrap from the end of the text to its start.

H4 used 1,500 units for every text because its other measures depend on length. Here each text is sampled at about its
own length, so long texts have narrower intervals than short ones. Overlapping windows add no new material.

**AA** is the number of equal neighbouring pairs divided by the number of all pairs that count, added up over the
windows of a pseudo-text. A pair counts only if both units are readable and next to each other in the same line and
window. Pairs never cross a damaged sign, a line, a tablet, a window or the wrap. Word boundaries are ignored, because
the tablets have none.

**Shuffled copy.** In every pseudo-text all readable units are put in random order across all its windows. Damaged
signs and line and window breaks stay where they are. This keeps the inventory, and removes the local order as well as
what a line's units have in common. For the 16 languages and the tablets, a second copy is shuffled only within each
line of each window. It is reported and never enters a rule. Unlike H4's, it may exchange units across a damaged sign in
the same line, and between two visits to a line when a window wraps. Pairs across the wrap never count.

**Comparison with a target.** The target is the tablets, or a known text in the gate. For pseudo-text *i*, let t be
the target's rate, A a text's rate and S the rate of its shuffled copy. Numbers are paired by *i* and never sorted
first. Each text has one series, used for every target, script, transcription and label assignment. Each transcription
has one series, used for both cuts.

* D = A − t.
* M = the mean over the Polynesian texts of |S − t| − |A − t|, with equal weights. It is positive when real text is
  closer than shuffled text.

**Intervals** run from the 2.5th to the 97.5th percentile (NumPy's default, not rounded). They describe sampling within
these texts, not a population of languages. Only the sign of a limit matters. All rates are fractions of whole numbers,
so if a limit is closer to 0 than 10⁻¹², its sign is worked out from the exact fractions. This is not a tolerance: a
limit of exactly 0 counts as 0 and nothing else does. Reports show the sign even when a limit rounds to 0.

**Random numbers.** Every series has its own stream, so no other text, script or extra check can change it. The
stream's name is the UTF-8 text `H5:seed:role:text:cut:script`, with decimal numbers for seed and script, and `-` for a
part that does not apply. Japanese has the cut name `kana` in both cuts, so its two cuts are identical.

NumPy streams use `default_rng` (PCG64), seeded with the first 16 bytes of the name's SHA-256 as a big-endian number:

| Role | Series | Text, cut, script in the name | Drawn from the stream |
|---|---|---|---|
| `text` | the 16 comparison texts and the genre texts | code, cut, `-` | starts, then shuffles |
| `tablets` | the tablets | transcription, `-`, `-` | starts, then shuffles |
| `target` | a known text as target, as it is | code, cut, `-` | starts |
| `target` | a known text as target, in a fake script | code, cut, 0 to 9 | starts |
| `null` | a known text as shuffled target: new windows, then shuffled | code, cut, `-` | starts, then shuffles |
| `lines` | second copy of the `text` or `tablets` windows, not for genre texts | as for that series | keys |

* **Starts:** the positions of all word starts, in text order, go into one call `rng.choice(starts, size=(1000,
  windows))`, with replacement and without a list of probabilities.
* **Shuffles:** for each pseudo-text in turn, its readable units, read window by window, are permuted by one call
  `rng.permutation` and put back into the readable places in the same reading order.
* **Keys:** for each pseudo-text in turn, one call `rng.random` gives one number to each readable unit in the same
  reading order. Within each window and line of the text, the units are sorted by their numbers.
* **The shuffled tablets** used as a target are the shuffled copies of the tablets' own windows, not a new sample.
* **Fake scripts** use Python's `random.Random(name)`. Role `script` (cut `-`) draws the settings of a script
  (`Distortion.sample`) once for each seed, language and number. Role `cipher` (with cut and number) then writes the
  whole text in it with `encipher`: which words become signs of their own, which pairs are joined, the variants and the
  damage. So the two cuts share a script's settings, but not its signs.

**Bad input stops the run.** A missing text, cut, script or draw, a pseudo-text without a pair that counts, or a rate
that is not a number is an error. Nothing is dropped or drawn again, and there is no verdict.

## Rules

**Kill rules.** Each one is checked in both cuts, and one failure in one cut is enough.

* **K1, no clear gain over shuffled text:** the lower limit of M is 0 or less.
* **K2, clearly outside the range:** the tablets are clearly above all seven Polynesian texts (every upper limit of D
  is below 0) or clearly below all seven (every lower limit is above 0).
* **K3, not clearly above every other language:** the upper limit of D is 0 or more for any of the nine other texts.

A rule that is met does not prove the opposite. K1 does not show that shuffled text is *equally* close, and K3 can be
met by a text that repeats far more than the tablets. Passing K2 does not show that any text is *close* to the
tablets. The report therefore says for every D whether its interval is below 0, includes 0 or is above 0. K1 is an
average, so one language can decide it. The report shows each language's gain, and M with each language left out.

**Gate: can the method recognise known languages?** (lab rule 3) This is H5's benchmark. It is part of
`rongolab benchmark`, runs with the same seed, inputs and settings, and is saved before any tablet rate is computed.
Each of the 16 languages takes a turn as the target and is left out of the comparison texts. It is *called
Polynesian* in a cut if none of K1 to K3 is met there with the languages that remain. The gate does not depend on
the transcription, so there is one gate for each seed.

* **Plain half:** the target is the text itself, in separate random samples. A one-to-one cipher cannot change any
  rate. The run checks this, and stops if it is not so.
* **Fake-script half:** the whole target is written in 10 fake scripts before sampling, `encipher` with
  `Distortion.sample(rng, p_none=0)`. Each script has one set of settings, the same in both cuts. In each cut on its
  own, the language is called Polynesian if at least 6 of the 10 scripts meet none of the three rules there. The
  comparison texts are never enciphered.
* **Pass:** in both halves and both cuts, at least 4 of the 7 Polynesian languages and none of the 9 others are
  called Polynesian.

The language that is the target is left out everywhere, and M is then the mean over the Polynesian texts that remain.
Zero false calls means that no other language may be called in any part. Several could be: the fake scripts and the
separate samples of the targets make their calls partly independent, so K3 does not rule out more than one. A
single false call therefore fails the gate even if all seven Polynesian languages are recognised. The languages with
the lowest and highest rate have a harder task, because leaving them out can narrow the range. That is accepted:
otherwise a language would be compared with itself.

As a check on chance, the run repeats the whole gate for all 11,440 ways to label seven of the 16 languages
"Polynesian" and counts how many pass in all four parts. The languages are related and were seen before, so this is
not a p-value.

**Verdict for each transcription, first for seed 0 and seed 1 separately:**

| Verdict | When |
|---|---|
| **not evidence: method not validated** | the gate fails. The tablets are then not compared |
| **not evidence** | the gate passes and any of K1 to K3 is met |
| **still open** | the gate passes and no kill rule is met |

The final verdict compares the labels of seeds 0 and 1. If they are equal, that is the verdict. If they differ in any
way, it is **undecided**. There is no verdict "supported", and no final verdict until both runs are complete.

**What the verdicts mean:**

* **Not evidence:** with these texts and this method the match did not pass the test, so the plain AA rate may not be
  quoted as an argument for a Polynesian-type language on this basis. It does not show that the tablets are not
  Polynesian, and a better method may ask again.
* **Not evidence: method not validated:** the gate missed at least one of its requirements. For that seed no comparison
  with the tablets is validated, and none is made.
* **Still open:** no rule was met. Nothing more.
* **Undecided:** the labels of the two registered seeds differ.

None of them says anything about order, syllables, language family or ancestry. A result that holds in only one or two
transcriptions is called transcription-dependent (lab rule 6).

## Always reported

* **Rates:** AA and shuffled AA for the tablets, all 16 texts and the genre texts, and D for every text, in both cuts.
  Finnish, Basque, Turkish and Japanese are named in the text and not only in a table.
* **Shuffled copies of the nine other texts** against the tablets, shuffled across the pseudo-text and within lines.
* **Shuffled targets** (lab rule 4): the shuffled tablets, and a shuffled sample of every known language, are judged by
  the same rules. For each transcription the report compares which rules the real and the shuffled tablets meet, in each
  cut. If both cuts agree, it says that the result is reproduced after shuffling. That does not show that the order of
  the signs is irrelevant, and a difference does not show what causes it. This is a check and not a rule.
* **Controls and K1:** for each of the four controls, its gain minus M. If the upper limit is 0 or more, no gain
  advantage over that control is established.
* **Gate:** for each of its four parts who was called, both hit rates, their balanced accuracy, 95% intervals for all
  three (2,000 resamples of languages within each group, with a new `default_rng(0)` for each part, in panel order,
  Polynesian first), chance (0.5), and the number of label assignments that would also pass. For every target and
  script: M, the rules met, and the texts responsible.
* **Verdicts:** which seed, cut, rule and text decided each one, the two genre flags, and the gate's accuracy and run
  next to the tablets' results. If the gate fails, the skipped parts are listed as skipped. The second report shows for
  both seeds the label, the reasons, the genre flags, the gate's run and its accuracy.

## Confounds

* Glyphs are compared with syllables. If signs are words or phrases, none of this applies.
* UDHR texts are modern legal translations of one document. Among the 16 texts only the Rapa Nui one is chant.
* The Polynesian languages are close relatives, and so are the two Quechua texts. Sixteen texts are fewer than sixteen
  independent cases.
* Texts are short and differ in length. Reading errors, line lengths and damage differ too.
* The windows come from all ten tablets together, so the interval does not cover tablets we do not have.
* The tablets, all 16 texts and H4's results have been seen before.

## Running and checking

* **Code:** `rongolab/experiments/plain_rates.py`. `rongolab plain-rates --seed 0` runs the gate and then the tablets.
  `rongolab plain-rates --seed 1 --with <run of seed 0>` does the same and gives the final verdict. `rongolab benchmark
  --engines plain-rates` runs the gate alone. Tests use made-up text with known answers and cover every rule in both
  directions.
* **Results follow from the stored samples.** Each run saves its samples, reads them back, checks that every registered
  series is there with the right number of rates between 0 and 1, and works out everything else from them.
* **Pairing.** The second run refuses the first if a file of it or of its gate is missing, if its settings differ in
  anything but the seed (rules, all Python files of the package, prepared texts, raw data, number of samples, Python,
  NumPy, the kana converter), or if its saved gate, comparisons, reasons or labels are not what its samples give.
* **Which code.** Every run stores one hash of all Python files of the package (`code_sha256`), and every report shows
  it. Before the first real run it is compared with the hash of the code that Codex checked. None of these files may
  change between the first real run and the end of Codex's verification.
* **Verification:** Codex re-runs it from a clean checkout with seed 2, gate first, with the same `design_sha256` and
  `code_sha256`. It also recomputes the gate, K1 to K3 and the verdicts from the stored samples of seeds 0 and 1 with
  its own code. Seed 2 is reported beside the registered pair, with any differences. It cannot replace a registered seed
  or break a tie. While the two agents disagree, the result is under review.

## Changes after Codex's first review (task 4)

| Codex's point | What changed |
|---|---|
| The gate's limit on false calls could never fail | Confirmed. The gate now has fake scripts, its own samples for each target, and a limit of zero |
| Compare with shuffled text (lab rules 4 and 5) | Now K1, and the first question |
| Matching inventories needs one exact procedure, and splitting signs by passage is a strong assumption | Taken out of H5. It is needed only if H5 stays open |
| The old clustering rule P2 cannot show how signs were split | Taken out with it. A first look at H4's stored values raised doubts about it in raw, but H4 never ran the matched shuffle that P2 describes |
| The verdict claimed too much | "Supported" is gone |
| Fix the panel and describe the cuts exactly | Done above |
| Keep the Test A question separate | Removed. It needs its own file |

Codex proposed 5 of 7 and at most 1 of 9 for the gate, held-out halves of each text, and new fake-script conventions
for every pseudo-text. H5 instead uses 4 of 7 and none of 9, whole texts (the target language is left out completely),
and one set of conventions per script, as a real script would have. These choices were made on made-up text only.

## Changes after Codex's second review (task 9)

| Codex's point | What changed |
|---|---|
| K1 shuffles the known texts and never the tablets, so H5 cannot show anything about order | Confirmed on made-up text. The claim about order is gone, and shuffled targets are always reported |
| "What is already known" quoted counts nobody can check and made K3 sound decided | Replaced by numbers from H4's stored runs, now with the tablets' shuffled rates and what H4 suggests for K1 |
| The reason for leaving out the genre texts is out of date | New reason, and a flag beside each verdict |
| Sampling, shuffling and random numbers left room for different answers | Written out. The copies shuffled within lines now have their own stream, because they changed the main shuffles |
| An exact tie could flip K1 when texts were listed in another order | Confirmed. Signs near 0 now come from exact fractions |
| The rule names claimed too much | K1 and K3 renamed. The limits are the same |
| The "1.9%" described another event than the gate | Removed. The run counts the real thing |
| The gate was not part of `rongolab benchmark` | It is now |
| "Not evidence" sounded like a permanent ban | Reworded |
| Seeds could be paired although code or texts had changed, and an incomplete gate could pass | The second run names the first one and checks it. Incomplete input is an error |
| The reports did not show why a verdict was reached | See "Always reported" |

Codex accepted the four choices listed above that differ from its first review.

## Changes after Codex's third review (task 13)

| Codex's point | What changed |
|---|---|
| "What is already known" left out the strongest evidence against H5 | H4's average gain includes 0 in every transcription and seed. It is now stated, and the forecast for raw and clean is gone |
| "The same rate would get the same verdict" is false | Confirmed. Reworded, and agreement after shuffling is no longer called independence from order |
| The random draws could still be read in different ways | Written out as a table with the exact calls. The draws are the same as before |
| The reason for allowing no false call was wrong, and a failed gate was described too strongly | Reworded. The limit is the same |
| The second seed accepted a first seed without its gate or samples | The first run is worked out again from its samples and must match |
| An interrupted real run did not fix the rules, and a short gate was possible | The first provenance record fixes them, and there is no short gate |
| Only part of the code was covered by the hash | All Python files of the package are, and a real run needs committed code |
| Missing or broken series could pass | Every series is checked before anything is worked out |
| The paired report could hide what the first seed found | It shows labels, reasons, flags and gate accuracy of both seeds |

Two suggestions were not taken up. There is no separate lock file, because the first provenance record does the same
job and a file beside it could be deleted just as easily. The program does not know which code hash Codex approved.
That comparison is made by hand before the first real run.

No limit, text, cut, sample size or number of scripts has changed since commit `98e86e1`.

## If H5 stays open

A follow-up is worth doing only for a transcription that is still open in both seeds, after Codex's check is settled.

The next test gets its own file, reviewed and committed before its code. It must cover explanation (c) and:

* match the texts' inventories with one exact procedure, using Codex's list of requirements, and keep the clustering
  rule as a requirement;
* use the languages named here on 21 December 2026, before any of their texts was opened. Not Austronesian: `shp`,
  `cni`, `arl`, `huu`, `guc`, `swh`, `sna`, `yor`. Austronesian but not Polynesian: `fij`, `plt`, `cha`, `tet`. A
  missing text is not replaced;
* get the user's approval before any download, with the terms of use in `data/SOURCES.md` first.
