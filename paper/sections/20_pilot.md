# From symmetry to code

## An exploratory pilot

The pilot used nine files of one Python package (AxisForgeBO, commit `80013bc`): five to train a byte-level BPE with 192 merges, two for development and two for audit. Every result below was reproduced exactly from the pinned sources; the pilot data are treated as observed and play no role in the confirmatory test.

*Orientation of repeated merges.* The trained vocabulary has eight effective self-pairs, the first four of them runs of spaces. Reversing the scanning direction of the merge of two spaces removed the damage of prepending a space (mean affected span 9.886 → 0.010 bytes in 202 audit lines) and left the token count unchanged, but on the 180 indented lines the mean loss of inserting at the *end* of the indentation rose from 3.661 to 10.983. The two operations yield the same text; the orientation only decides which history is served, as Lemma 1 predicts.

*Isolating the indentation.* With the indentation tokenized separately, keeping the left-greedy token multiset but placing it around the centre (second half reversed) lowered the mean loss of a uniformly placed space from 6.015 to 4.105 bytes (−31.75%) and the share of edits that lose at least 8 bytes from 45.70% to 13.38%, at the same 4251 tokens. The layered program tied with this simple rule at the reference cap 4 and gained 0.6% at cap 8. The audit widths were only 4, 8, 12, 16 and 20 spaces.

*Bayesian search.* A Gaussian-process search for the best orientation of the eight self-pairs did not beat random search at 16 evaluations. In our replay a one-bit-flip sweep found an optimum at its second evaluation for all 64 seeds.

## Is the simple centre an accident of the menu?

We compared the simple centre with the complete policy space: every segmentation into runs of $\{1, 2, 4, 8, 16\}$ spaces with the same number of tokens per width. For the pilot widths, which are not adjacent, the best consistent policy is the best pair per transition, found with the oracle. Under a uniform cursor and cap 4 the simple centre *is* that optimum (4.105); under a cursor concentrated on the two ends it is within 0.002 bytes. Only with cap 2, where equal token counts allow mixtures of 1- and 4-space tokens, does the full space gain more (2.300 against 3.007). The ranking depends on the cursor: if the user always types at the end of the indentation, the left-greedy segmentation loses nothing and the centre loses 3.78 bytes.

With consecutive synthetic widths 1–20 (where consistency across widths binds), the pilot menu contained the optimum of the complete space for caps 4 and 8, and the route improved on the simple centre by 9–11%. The per-transition oracle was within 1% of the consistent optimum. These exploratory checks motivated the confirmatory prediction below; they also show that the advantage of the route depends on which widths occur next to each other.
