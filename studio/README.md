# Rongorongo research studio

The studio runs a separate comparison using the [shared raw data](../data/SOURCES.md). Run its commands inside this directory so Python imports the studio implementation.

- [Initial hypothesis and rejection criteria](research/hypotheses/structure.md)
- [Primary report](results/profiles-41-137-811/report.md) and [data](results/profiles-41-137-811/report.json)
- [Second seed set](results/profiles-97-389-1021/report.md)
- [Position-by-position reader audit](results/loader-audit.json)
- [Independent metric comparison](results/metric-audit.json)

Both seed sets were run by the same implementer. Independent review of this new protocol remains outstanding. Read the two runs together. Exact language accuracy is measured on different articles of the same document. A separate transfer test removes the target language and, for Quechua, both varieties. It refits normalizers and centroids with the remaining references at the original window budget. The latter test is more relevant to an unknown language.

## Reproduce from this directory

From the repository root, after [installing the lab](../README.md#quick-start), run

```sh
cd studio
../.venv/bin/python -m pytest -q
../.venv/bin/python -m rongolab benchmark
../.venv/bin/python -m rongolab.check_counts ..
../.venv/bin/python -m rongolab.metric_audit ..
../.venv/bin/python -m rongolab run --seeds 97 389 1021
../.venv/bin/python -m rongolab run
```

A run always benchmarks first. Use three distinct fresh seeds for independent review. Reusing seeds overwrites the corresponding output files. The optional checks above invoke the lab implementation in separate processes. The local image archive, embedded viewers and their optional `render` assets are excluded. Use the [static lab viewer](../site/README.md) to explore the shared results.

## How to read the evidence

1. Check the validation trial for the selected unit. The familiar-language and unknown-language tests answer different questions. Bootstrap intervals for accuracy resample languages within panels. There is only one source document per modern language.
2. The contrast is the South American distance minus the Polynesian distance. Each input is a profile of recurrence statistics. The blend is a convex combination of panel profiles. Its weight has no interpretation as a fraction of borrowed vocabulary. Whole-tablet bootstrap intervals summarize the observed objects and freeze the fitted folds.
3. The two-sided order test asks whether the contrast changes after shuffling. A statistically unusual contrast can coexist with a worse absolute match. The minimum two-sided p-value with 399 draws is 0.005. A small blend p-value can occur at zero gain if shuffled blends usually lose. Require a positive gain interval as well. A random one-to-one relabeling mathematically preserves all features.
4. After the initial analysis, two additional conservative checks flagged any control centroid at least as close and any leading panel equally close or closer after shuffling. The unseen-language test and alternate seed analysis are additional diagnostics. The primary reference panels and feature set remained fixed.
5. Hold out one entire object per fold for fitting the blend. Single-panel references use no tablet data. Keep G and P as representatives. Exclude whole lines containing exact shared eight-token spans or clean six-token matches to the supplied parallel list. Short or variant parallels may survive. D and N cannot supply a full window in all three versions. Same objects and excluded lines do not guarantee identical physical coverage after resegmentation.
6. Inspect raw-reader discrepancies before pooling results. In the initial snapshot, five positions on D involved an internal 000 or a parenthesized range. Three positions on P and S involved number padding. The local reader treats the five as gaps. Each audit identifies the tested sibling source by digest. Comparisons of the 15 scalar statistics use identical inputs to separate parser effects from arithmetic. The Zipf calculation uses the top 100 ranks in both implementations.

## Provenance and limits

The shared raw data come from [Jonas Gregorio de Souza’s rongopy](https://github.com/jgregoriods/rongopy) and [NLTK UDHR2](https://github.com/nltk/nltk_data). Retain the supplied rongopy LICENSE.md and attribution with the data. See [data sources and limitations](../data/SOURCES.md).

The saved report hashes identify the source files used for each historical run. The studio command entry point (`rongolab/__main__.py`) has changed since those runs and excludes the private archive renderer. The comparison engine and corpus loader match their recorded hashes.

The three tablet files are related encodings. They are not independent witnesses. The syllable proxy splits after written vowels and retains final codas. Letters include internal apostrophes. Japanese uses Hepburn romanization and is omitted for words. Modern legal translations and Rapa Nui recitations differ in age, topic and genre. Recitations are an auxiliary reference only. This design addresses structural transfer. It does not replicate the mapping study by [Korovina (2026)](https://lrec.elra.info/lrec2026-ws-lt4hala-16), test actual contact, or propose a reading.
