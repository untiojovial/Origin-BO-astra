## A pre-registered external study

**Protocol.** Before any confirmation data were analysed we froze the hypotheses, margins, comparators, corpus rules, edit models and analysis code (commits `e2c7d83` and `9c166b1`; deviations, all technical and recorded before the confirmation split was opened, are listed in the repository). The corpus is a fixed list of 242 public projects, 134 Python distributions from PyPI in 68 families and 108 Rust crates from crates.io in 41 families, each at its latest stable release before 26 December 2026. A *family* groups the projects of one organization or main author. Families were assigned by a salted hash, within each language, to *train* (30%), *dev* (20%) and *confirm* (50%): 76, 46 and 120 projects. Duplicate files were removed across splits, at most 200 code files were taken per project, and vendored, binary and minified files were excluded. Train fitted a byte-level BPE with 256 merges (and a 1024-merge reference) on 2.9 MB of code; its first three merges are runs of 2, 4 and 8 spaces. Dev fitted the route weights and estimated the variance for the power analysis. The confirmation split was analysed once. One crate had no space-indented lines, which leaves 119 projects (68 Python, 51 Rust) with 1.87 million indented lines.

**Edits and policies.** The primary edit inserts one space at a uniformly random gap of the leading indentation (widths 1–32), as in the pilot. The indentation is tokenized separately from the rest of the line, which is encoded by the BPE. At reference cap $b$ every isolated policy uses the same number of tokens per width as the left-greedy segmentation `left`$_b$; `centre`$_b$ is its token multiset with the second half reversed, and `route`$_b$ is the layered program with dev weights. `best`$_b$ is the per-transition oracle over every composition into runs of $\{1, 2, 4, 8, 16\}$ spaces with the same token counts. It sees the evaluation widths, so it is a bound, not a policy.

**Primary hypothesis.** The pre-registered question was whether the route reduces the mean loss relative to the simple centre at $b = 8$, with an equivalence margin of $\pm 0.25$ bytes per edit (TOST, $\alpha = 0.05$). The dev projects required 106 projects for 80% power; 119 were available. The route was better by $-0.166$ bytes per edit (90% CI $[-0.183, -0.150]$; 95% CI $[-0.186, -0.147]$; bootstrap 95% $[-0.187, -0.147]$), in Python ($-0.174$) and in Rust ($-0.156$). The interval lies inside the margin: by the pre-registered rule the two policies are equivalent, and the simple centre is the constructive result. The difference is nevertheless systematic ($p < 10^{-30}$, one-sided), it equals 2.9% of the centre's loss (5.502 against 5.668 bytes), and the route reaches the per-transition oracle `best`$_8$ exactly. We report it as a small, real gain that does not meet the materiality threshold we set in advance.

**Key secondary.** At $b = 4$ the simple centre reduced the mean loss of the left-greedy segmentation by 26.2% (95% CI 25.3–27.0%; Python 28.1%, Rust 23.6%) at the same token counts, against 31.75% in the pilot. At this cap the centre is within 0.2% of the oracle (3.929 against 3.921), and the route adds nothing (3.923).

![Confirmation split, one point per project. Left: primary outcome with the pre-registered equivalence margin. Right: relative reduction of the simple centre against the left-greedy segmentation at $b = 4$.](figures/fig_confirm.png){width=95%}

**Descriptive results.** Table 1 lists the mean loss of every policy under four cursor laws. Three findings stand out.

*The cursor law decides the ranking.* If the user always types at the end of the indentation, the left-greedy segmentations lose almost nothing (0.01 bytes) while the route optimized for a uniform cursor loses 6.62 bytes, the worst value in the table; typing at the start reverses the order. A simple centre is the robust choice when the cursor is unknown; when it is known, Proposition 6 says where the single-byte tokens belong.

*Isolation, compression and vocabulary size trade against each other.* Whole-line BPE lost 7.87 bytes per edit at 0.510 tokens per byte. Isolating the indentation costs tokens (0.537, 0.520 and 0.517 tokens per byte at caps 4, 8 and 16; one token per space, 0.678) and, with the simple centre at cap 4, halves the loss (3.93). A larger vocabulary (1024 merges) compresses more (0.389) and loses more (9.23), as Theorem 3 predicts.

*Runs are not scarce in code.* Leading spaces are 18.8% of the code bytes. For one edit placed uniformly over all gaps of a line, 28.7% of edits fall in a leading run, and under whole-line BPE they produce 64.5% of the total loss. Isolation with the simple centre lowers the mean loss of such edits from 3.59 to 2.28 bytes (−36%). Odd widths are rare (0.57% of indented lines; 2024 lines make the 9 → 10 transition) and cost more under every policy.

| policy | uniform | start | end | edges | $\Pr[D \ge 8]$ |
|---|---|---|---|---|---|
| left$_4$ | 5.363 | 8.133 | 0.008 | 4.717 | 0.323 |
| centre$_4$ | 3.929 | 5.256 | 2.894 | 4.002 | 0.104 |
| route$_4$ | 3.923 | 2.895 | 5.247 | 3.997 | 0.103 |
| best$_4$ (bound) | 3.921 | 0.008 | 0.008 | 3.976 | — |
| left$_8$ | 6.341 | 8.133 | 0.012 | 5.207 | 0.488 |
| centre$_8$ | 5.668 | 6.826 | 1.616 | 4.945 | 0.494 |
| route$_8$ | 5.502 | 1.521 | 6.624 | 4.787 | 0.488 |
| best$_8$ (bound) | 5.502 | 0.011 | 0.011 | 4.787 | — |
| one token per space | 0 | 0 | 0 | 0 | 0 |
| whole-line BPE, 256 merges | 7.869 | 8.705 | 1.376 | 6.455 | 0.622 |
| whole-line BPE, 1024 merges | 9.234 | 9.657 | 4.878 | 8.251 | 0.670 |

: Table 1. Mean loss per edit (bytes) on the confirmation split, averaged over projects, for an insertion of one space in the leading indentation under four cursor laws ("edges": half the mass on the two extreme gaps).

*Soft tabs.* Inserting four spaces at a multiple of four, every isolated policy with tokens of at most four spaces lost nothing, as Lemma 1′ predicts, while caps of 8 lost 5.4–5.8 bytes and whole-line BPE 8.7.

**Equal compute.** We rebuilt the orientation search of the pilot on the new vocabulary: eight effective self-pairs, 256 plans scored on 20 000 dev lines with the pilot loss. With 16 evaluations and 64 seeds, the AxisForgeBO Gaussian process left a mean gap of 0.00195 to the dev optimum, random search 0.00045, and the one-bit-flip sweep reached an optimum at its third evaluation for every seed. Scored once on 20 000 confirmation lines, the plans chosen by the sweep had zero regret, random search 0.00056 and the Gaussian process 0.00138. The Gaussian process does not earn its place here: a trivial heuristic dominates it at equal evaluations and lower cost.

**Engineering.** An incremental index keeps tokens with absolute offsets, re-tokenizes only the edited line and stores line starts in a Fenwick tree [@fenwick1994cumulative]. Over 20 confirmation files and 24 000 random edits (half in leading runs), its IDs and offsets matched a full reconstruction after every edit, for both tokenizers and both offset strategies. Median time per edit was 70 µs with deferred offsets (99th percentile 124 µs), 216 µs when every later offset is rewritten (1.1 ms), and 6.7 ms for a full re-tokenization (45 ms); peak extra memory 42 kB, 70 kB and 1.1 MB. Isolation did not slow the index (44 µs median). Lost tokens always formed a single contiguous fragment, so support for sparse updates brought no benefit for these policies. Building the route table takes 0.02 s once; applying it is a table lookup.

