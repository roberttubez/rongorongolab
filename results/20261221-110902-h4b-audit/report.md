# Independent H4b audit

See [review](../../research/reviews/2026-12-21-H4b-seeds345.md) and audit.json.
Test A distorted group LOLO 0.78 [0.61, 0.92], chance 0.33. This audit checks decisions, not language identity.
Intervals are 2.5th, 50th and 97.5th percentiles. K5 lists tablet then Kalevala intervals in rep1, rep2 order.
Margin bootstrap lists original, blank and blank minus original. Source arrays give lines, words, upper middle and conventional median, in original, blank, cleaning, both order.
To reproduce at the pinned commit, copy the six task 7 CLI outputs into results, place h4b_audit.py in rongolab/experiments and run python -m rongolab.experiments.h4b_audit.
