# H1: Rongorongo has the structure of a Polynesian-type syllabary

**Status:** open, weakened by v0.1 (see `research/findings/2026-12-20-v0.1-first-results.md`)

**Claim.** Written as a (partly logo-)syllabic script, the tablets' sign sequences are
structurally closer to Polynesian languages than to South American languages or controls.

**Prediction.** Test A gives a Polynesian group share > 0.5 in all three transcriptions, the
tablets are typical of the Polynesian cloud (typicality < 95), and the vote survives removing
any single feature family.

**Test.** `rongolab structural` with the LOLO-validated classifier; `rongolab decipher` as a
secondary check (Rapa Nui and other Polynesian models should give the highest `zgain`).

**Kill criterion.** Any of: Polynesian share < 0.5 in a transcription; typicality ≥ 95 in all
transcriptions; Polynesian vote disappears when the repetition features are removed.

**Known confounds.** The test also puts Japanese (unrelated, CV-moraic) with Polynesian, so it
detects *Polynesian-type phonotactics*, not ancestry. Rapa Nui is the only chant-genre text.
