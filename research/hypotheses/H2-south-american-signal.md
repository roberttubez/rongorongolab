# H2: Rongorongo carries a South American linguistic signal

**Status:** open, not supported by v0.1

**Claim.** The tablets' sign sequences are structurally closer to South American languages
(Quechua, Aymara, Mapudungun, Guaraní; later Mochica, Puquina, Muisca) than to Polynesian ones.

**Prediction.** Test A gives a South American group share above both other groups in at least
two of three transcriptions; Test B gives South American models a higher mean `zgain` than
Polynesian models, beyond the benchmark's measured bias.

**Test.** `rongolab structural`, `rongolab decipher`.

**Kill criterion.** South American share below the control share in all transcriptions, and
no South American model in Test B's top three for any transcription.

**Known confounds.** Only modern UDHR translations are available (Spanish loans, legal
register). The most interesting candidates (Mochica, Puquina) are not in the set yet. A South
American language written logographically or at the morpheme level would not be detected by a
syllable-level test.
