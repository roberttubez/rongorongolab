# H3: a mixed model explains the tablets better than any single language

**Status:** not yet testable (needs Test C)

**Claim.** A model mixing a Polynesian syllabary with a second component (South American
vocabulary written logographically, or borrowed ritual sequences) explains the tablets better
than either pure model, *after* paying for its extra parameters.

**Test needed.** Mixture language models in `rongolab/anneal.py` (a glyph may map to a syllable
of language A or to a word of language B), scored by held-out likelihood on whole held-out
tablets, with the complexity penalty calibrated on shuffled text and on synthetic mixed ciphers
whose answer is known (e.g. Māori text with Quechua words inserted at a known rate).

**Kill criterion.** The mixed model's held-out gain over the best pure model is no larger than
the gain the same mixed model gets on pure (unmixed) synthetic ciphers.
