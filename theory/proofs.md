# Self-contained proofs

Status labels follow `docs/claims.md`: **Theorem** means a complete proof is given here; **Observation** means an exact computation or exhaustive check, not a proof; **Conjecture** means neither. Every statement points to the test or script that checks it.

## 1. Model

Let `x = a^n` be `n` copies of one byte. The gaps are `k = 0, …, n`; inserting `a` after `k` bytes always gives `y = a^(n+1)`. A *segmentation* of a string of length `L` is a partition of `[0, L)` into half-open intervals of positive length (tokens). A deterministic, stateless tokenizer fixes one segmentation `P` of `x` and one segmentation `Q` of `y`; `Q` cannot depend on `k`, because `y` does not.

The insertion at gap `k` moves old byte `p` to `μ_k(p) = p` if `p < k` and `p + 1` otherwise. An old token `I ∈ P` *survives* at `k` when `μ_k(I) ∈ Q` as a set. The *origin loss* is

```
D(k) = Σ_{I ∈ P} |I| · [μ_k(I) ∉ Q].
```

Two facts follow at once from the definition.

* **(O1) Interior.** If `i < k < j` for `I = [i, j)`, then `μ_k(I)` is not an interval, so `I` is lost whatever `Q` is.
* **(O2) Sides.** If `j ≤ k` then `μ_k(I) = I` (unshifted); if `k ≤ i` then `μ_k(I) = I + 1` (shifted). A token that touches the gap (`j = k` or `i = k`) is on a side, not in the interior.

`D` measures provenance of byte intervals: which old token boundaries are still valid. It is not the edit distance between ID sequences (`tests/test_provenance.py::test_id_distance_is_not_D` gives the example `(4,4) → (4,1,4)`: ID distance 1 for every gap, `D ∈ {0, 4}` depending on the gap), and it says nothing by itself about model latency or attention caches.

Notation: `s` is the number of single-byte tokens of `P`, `m = n − s` the number of *grouped* bytes (bytes in tokens of length at least two), and `u(k)` the number of grouped bytes before gap `k`. `u` goes from `0` to `m` in steps of `0` or `1`. `K` denotes the random gap; unless stated otherwise it is uniform on `{0, …, n}`.

## 2. Incompatibility lemma (page 4)

**Lemma 1 (Theorem).** For all gaps `i ≤ j`, `D(i) + D(j) ≥ u(j) − u(i)`.

*Proof.* Let `p` be a grouped byte with `i ≤ p < j` and let `I = [a, b)` be its token, `b − a ≥ 2`. We show that `I` is lost at `i` or at `j`. If `a < i < b` or `a < j < b`, it is lost there by (O1). Otherwise, since `b > p ≥ i`, the first alternative fails only if `a ≥ i`, so `μ_i(I) = I + 1`. Since `a ≤ p < j`, the second fails only if `b ≤ j`, so `μ_j(I) = I`. If `I` survived at both gaps, `Q` would contain `[a, b)` and `[a + 1, b + 1)`, which share `[a + 1, b)`, a non-empty set because `b − a ≥ 2`. A partition cannot contain two overlapping intervals. Hence `p` is counted in `D(i)` or in `D(j)`. There are `u(j) − u(i)` such bytes. ∎

The proof uses only that `Q` is one partition chosen without knowing `k`. It holds for every vocabulary and every deterministic stateless segmenter, BPE or not. Single-byte tokens are exempt because `[p, p+1)` and `[p+1, p+2)` do not overlap.

Checks: exhaustively for every pair `(P, Q)` with `n ≤ 8` (43 690 pairs), and for random pairs up to `n = 300` (`tests/test_lemma.py`). The delivered `geometry.check` tested the weaker inequality `D(i) + D(j) ≥ |i − j| − s`.

**Corollary 2 (Theorem, counting).** For every integer `r ≥ 0`, `N(r) := #{k : D(k) ≤ r} ≤ min(n + 1, s + 2r + 1)`.

*Proof.* By Lemma 1 the gaps with `D ≤ r` have `u` values in an interval of length `2r`, so they take at most `2r + 1` distinct values. The gaps that share one value `v` of `u` form a block of consecutive gaps separated only by single-byte tokens; such a block has `1 +` (number of single bytes inside it) gaps. Summing over at most `2r + 1` values gives at most `2r + 1 + s`. ∎

**Corollary 3 (Theorem, finite bounds, uniform `K`).**

* tail: `Pr[D(K) > r] ≥ max(0, m − 2r)/(n + 1)`;
* mean: `E[D(K)] ≥ ⌊(m + 1)²/4⌋ / (n + 1)`;
* worst case: `max_k D(k) ≥ ⌈m/2⌉`;
* quantile: `Q(q) := min{r : Pr[D ≤ r] ≥ q} ≥ max(0, ⌈(q(n + 1) − s − 1)/2⌉)`.

*Proof.* The tail is Corollary 2. For the mean, `E[D] = Σ_{r≥0} Pr[D > r] ≥ Σ_{r=0}^{⌈m/2⌉−1} (m − 2r)/(n + 1)`; the numerator `m + (m−2) + …` equals `m(m+2)/4` for even `m` and `(m+1)²/4` for odd `m`, that is `⌊(m+1)²/4⌋` in both cases. The worst case follows from `N(max D) = n + 1 ≤ s + 2 max D + 1`. The quantile is the smallest `r` allowed by Corollary 2. ∎

The PDF prints the mean and worst-case bounds without their floor and ceiling brackets (lost in typesetting); the statements above restore them. `frontier.mean_bound` sums the tail exactly and agrees with the closed form for all `n < 80`, `s ≤ n` (`tests/test_lemma.py::test_closed_form`).

**Observation 4 (tightness for small n).** For `n ≤ 8` and each `s`, the exhaustive minimum of `Σ_k D(k)` over all pairs `(P, Q)` exceeds `(n + 1)` times the mean bound by at most 5 bytes (`results/new/theory/tightness.json`, script `experiments/theory/tightness.py`, test `Tightness`).

**Remark 5 (a run inside fixed text, Theorem).** Let `x = L a^n R`. Only the `n + 1` gaps inside the run produce the same edited text, so only they are confused. Count in `D` only the bytes of the run, and let `u` count run bytes whose token has length at least two (the token may leave the run). The proof of Lemma 1 is unchanged: tokens that cross the run boundary are covered by (O1) and (O2) at the same two gaps. Checked on random texts and segmentations (`test_run_inside_text`).

**Lemma 1′ (Theorem, block insertions).** Insert `L ≥ 1` copies of `a` after `k` bytes, so `y = a^(n+L)` and old byte `p` moves to `p + L·[p ≥ k]`. Then `D(i) + D(j) ≥ v(j) − v(i)`, where `v(k)` counts bytes before `k` in tokens of length greater than `L`.

*Proof.* As for Lemma 1, with the shifted image `I + L`; `[a, b)` and `[a + L, b + L)` overlap exactly when `b − a > L`. ∎

Consequence for editors: a soft tab inserts `L = 4` spaces at a multiple of 4. If every indentation token has length at most 4 and the segmentation is aligned to multiples of 4, nothing is lost; tokens of 8 or 16 spaces are incompatible. Checked exhaustively for `L ≤ 4`, `n ≤ 7`, and on aligned policies (`BlockInsertion`).

## 3. Non-uniform cursor (page 8)

**Proposition 6 (Theorem, weighted bound).** For any law of `K`, with `F(p) = Pr[K ≤ p]`,

```
E[D(K)] ≥ Σ_{p grouped} min(F(p), 1 − F(p)),
```

and for every `P` with `s` single-byte tokens, `E[D(K)]` is at least the sum of the `n − s` smallest weights `w_p = min(F(p), 1 − F(p))`.

*Proof.* Let `p` be grouped, in `I = [a, b)`. If `[a, b) ∈ Q`, then `[a+1, b+1) ∉ Q` (overlap), so `I` survives only when `K ≥ b`, which implies `K > p`: `Pr[p lost] ≥ F(p)`. If `[a+1, b+1) ∈ Q`, `I` survives only when `K ≤ a ≤ p`, so `Pr[p lost] ≥ 1 − F(p)`. If neither image is in `Q`, `I` is always lost. Summing over grouped bytes gives the first bound; the grouped positions are `n − s` of the `n` positions, which gives the second. ∎

With `K` uniform, the second bound equals the mean bound of Corollary 3 exactly, for every `n < 90` and `s ≤ n` (`test_uniform_weighted_equals_page4_for_every_s`). The weights are largest where the cursor is most uncertain about which side to keep, which is where single-byte tokens should go. When all mass is on the end gap (typing after the indentation), every weight is zero and the left greedy segmentation has `D ≡ 0` there (`results/new/adversarial`).

## 4. Compression budget and attainment (pages 5–6)

**Theorem 7 (asymptotic frontier).** Let every token have length at most `b ≥ 2`, and let a family of segmentations `P_n` satisfy `limsup T_n/n ≤ c` with `1/b ≤ c ≤ 1`, where `T_n` counts tokens. Put `α = (bc − 1)/(b − 1)`. Then `limsup s_n/n ≤ α`, and for uniform `K`:

| normalized risk | lower bound on the liminf | b = 8, c = 1/8 |
|---|---|---|
| `E[D]/n` | `(1 − α)²/4` | 0.25 |
| `max D/n` | `(1 − α)/2` | 0.50 |
| `Q(q)/n` | `max(0, q − α)/2` | 0.475 (q = 0.95) |
| `Pr[D/n > t]`, `t ≥ 0` | `max(0, 1 − α − 2t)` | 0.60 (t = 0.2) |

*Proof.* `n = Σ|I| ≤ s + b(T − s)` gives `s ≤ (bT − n)/(b − 1)`, hence `limsup s/n ≤ α`. Insert `m/n ≥ 1 − s/n` into Corollary 3 and divide by `n`. ∎ (`c = α + (1 − α)/b` is the same identity solved for `c`.)

**Theorem 8 (attainment by two anchored ends and a literal centre).** Fix `b` and `α ∈ [0, 1]` (exact rational). Let `h_n = b⌊(1 − α)n/(2b)⌋` and `P_n = (b-blocks on [0, h_n)) + (single bytes on [h_n, n − h_n)) + (b-blocks on [n − h_n, n))`. Then `h_{n+1} − h_n ∈ {0, b}`, `T_n/n → c`, and

1. if `h_{n+1} = h_n = h`: `D(k) = b⌈(h − k)/b⌉` for `k ≤ h`, `0` for `h ≤ k ≤ n − h`, `b⌈(k − n + h)/b⌉` for `k ≥ n − h`;
2. if `h_{n+1} = h_n + b`: `D(k)` exceeds the expression in 1 by at most `2b`;
3. in all cases `|D(k) − d_n(k)| < 4b`, with `d_n(k) = max(0, (1 − α)n/2 − k, k − (1 + α)n/2)`.

*Proof.* (1) For `k ≤ h`, left blocks wholly before `k` keep their position and survive; a block containing `k` in its interior is lost (O1); blocks after `k` would need a shifted image, but `Q` has its left blocks at the same multiples of `b` and only single bytes in the centre, so they are lost; single bytes after `k` reappear shifted inside the new centre `[h, n + 1 − h)`; right blocks reappear shifted. Symmetrically on the right; in the centre every token survives. (2) When `h` grows by `b`, the old end blocks keep their anchors and only old single bytes within `b` of the new centre's ends lose their image: at most `b − 1` on one side and `b` on the other. (3) Rounding to a multiple of `b` adds less than `b`; `h_n` differs from `(1 − α)n/2` by less than `b`; the jump adds at most `2b`. ∎

Hence `E[D]/n → ∫_0^1 d = (1 − α)²/4`, `max D/n → (1 − α)/2`, and, since the limit profile has slope `±1` (no atom at positive levels), `Pr[D/n > t] → 1 − α − 2t` for every `t > 0` and `Q(q)/n → (q − α)/2` for `q > α`. The construction attains every bound of Theorem 7 except at `t = 0`. Checks: exact formula in case 1 and the `2b` excess in case 2 for `n < 200`; `|D − d| ≤ 4b` for `b ∈ {2, 3, 4, 8}`, eight values of `α` including `1/3` and `7/10`, `n < 600`; `n = 4096, b = 8, α = 0`: mean `0.250915`, max `0.5` (`tests/test_construction.py`).

**Proposition 9 (Theorem, the case t = 0).** If `D_n(k) = 0` for some `k`, then `T_{n+1} = T_n + 1`. Consequently, if `limsup T_n/n < 1`, then `Pr[D_n(K) > 0] = 1` for infinitely many `n`, for every deterministic family. The family of Theorem 8 attains `liminf_n Pr[D_n(K) > 0] = 1 − α` along the lengths where `h` does not jump.

*Proof.* `D(k) = 0` means every old token survives; their images cover all positions except the inserted byte, which must then be a token of its own, so `|Q| = |P| + 1`. If this happened for all large `n`, `T_n ≥ n − O(1)`, contradicting `limsup T_n/n < 1`. For the edge plan, when `h` is constant `D(k) = 0` exactly on the `n − 2h + 1` central gaps, so `Pr[D > 0] = 2h/(n + 1) → 1 − α`. ∎

So at `t = 0` the bound `1 − α` is a liminf, and no family with `c < 1` has `Pr[D > 0] → 1 − α` as a limit: its limsup is 1. The scaled profile's mass `α` at zero does not mean that a fraction `α` of edits cost exactly zero at every length.

**Rounding note.** `src/geometry.py` computes `h` with floats. For non-dyadic `α` this can floor one step lower (for example `α = 0.3`, `b = 2`, `n = 360`); the pilot uses dyadic `α` only and is unaffected. `originlab.frontier.edge_plan` uses exact fractions.

## 5. Side information for one transition (page 7)

A selector that knows `k` picks one of `M` fixed segmentations `Q_1, …, Q_M` of `y`; `D*(k) = min_j D_j(k)`.

**Theorem 10.** `N*(r) := #{k : D*(k) ≤ r} ≤ min(n + 1, s + M(2r + 1))`. Hence `Pr[D* > r] ≥ max(0, n + 1 − s − M(2r + 1))/(n + 1)`, `max D* ≥ ⌈(n + 1 − s − M)/(2M)⌉`, and in the regime of Theorem 7: `E[D*]/n ≳ (1 − α)²/(4M)`, `max D*/n ≳ (1 − α)/(2M)`, `Q*(q)/n ≳ (q − α)/(2M)`, `Pr[D*/n > t] ≳ 1 − α − 2Mt`.

*Proof.* Apply Corollary 2's argument to each `Q_j`: its gaps with `D_j ≤ r` use at most `2r + 1` values of `u`. The union over `j` uses at most `M(2r + 1)` values, and the single bytes add at most `s` gaps once. ∎

**Attainment (Theorem).** Old: `b`-blocks with the `s` single bytes in one run; option `j` inserts a single-byte token at `u = (2j + 1)m/(2M)`. All `s + 1` gaps inside the single-byte run share one value of `u`, so that run must sit at a quantization centre (we place it at `u = m/(2M)`). Then `D*(k)` is the distance in `u` from `u(k)` to the nearest centre, rounded to a multiple of `b`, and `E[D*]/n → (1 − α)²/(4M)`. Our first construction left the run at `u = m/2`, a cell boundary for even `M`; it missed the bound by a factor of 1.7 and was corrected (test `Quantizer.test_general_s`). The PDF's table for `α = 0` (`0.250915, 0.125885, 0.063370, 0.032112`; worst `0.5 … 0.0625`) is reproduced.

**Prior art.** After the reduction to the `u` coordinate this is `M`-level scalar quantization of a uniform variable under absolute error, whose optimum (uniform cells, error `Δ/4` for cell width `Δ`) is classical (Gersho and Gray 1992). The contribution here is the reduction, not the value `1/(4M)`. One bit halves the bound in this single-transition regime. Reconstructing the IDs from the text needs the index: `⌈log₂ M⌉` bits with a fixed-length code.

## 6. One transition versus a session of edits

**Proposition 11 (Theorem, returning to the canonical form).** Let `P_n`, `P_{n+1}` be canonical and `Q` any segmentation of `y`. Let `R(Q, P_{n+1})` count the bytes of `Q`-tokens that are not tokens of `P_{n+1}`. Then for every `k`, `D_{P_n→Q}(k) + R(Q, P_{n+1}) ≥ D_{P_n→P_{n+1}}(k)`.

*Proof.* Take a byte whose token `I` is lost in the canonical transition. If `I` is lost in the first step, the byte counts there. Otherwise `μ_k(I) ∈ Q`, and since `I` is lost canonically, `μ_k(I) ∉ P_{n+1}`, so `R` counts the image of the byte. ∎

So side information lowers the cost only if the system keeps the non-canonical segmentation. It is then stateful: after `E` edits the segmentation depends on the edit history, and a reader who rebuilds IDs from the text needs the index of every edit (up to `E⌈log₂ M⌉` bits) or must pay the canonical cost when it re-canonicalizes. Checked on random options (`test_recanonicalisation_is_subadditive`).

**Proposition 12 (Theorem, any information, any state).** If the system keeps a segmentation `P` of `a^n` with `T` tokens and chooses `Q` knowing `k`, then for uniform `K`, `E[D] ≥ Σ_{I∈P} |I|(|I| − 1)/(n + 1) ≥ (n²/T − n)/(n + 1)`. Equality holds for the rule that splits the crossed token around a new single-byte token.

*Proof.* (O1): each token loses itself at its `|I| − 1` interior gaps, whatever `Q` is; every other token can be kept. The second inequality is Cauchy–Schwarz, `Σ|I|² ≥ n²/T`. ∎

The bound is `O(1/c)` per edit at rate `c`, independent of `n`. A B-tree-like rule (the byte joins the token at the gap; a token longer than `b` splits in halves) keeps lengths in `[⌈b/2⌉, b]`, loses at most one token (`D ≤ b`) and uses at most `1/⌈b/2⌉` tokens per byte. Simulated sessions (`results/new/sessions`): 6.0 bytes per edit at 0.175 tokens per byte for `b = 8`, for runs growing from 64, 256 and 1024 bytes, against `0.25 n` per edit for the best canonical policy. This is the price of forgetting the cursor: `Θ(n)` without it, `Θ(n/M)` with `log₂ M` bits for one transition, `O(b)` with the cursor and a kept state.

## 7. The finite programs (pages 8–9)

**Route (page 9, Theorem).** For layers `L_n` (menus of segmentations of width `n`), weights `w_n` and a token price `λ`, the objective `Σ_n w_n (E[D(x_n → x_{n+1})] + λ|x_n|)` is a sum over adjacent pairs, so the forward recursion `F_{n+1}(y) = min_x F_n(x) + w_n(E[D(x, y)] + λ|x|)` is exact (shortest path in a layered graph). It is optimal within the menu and for this additive loss only. Checked against exhaustive enumeration and against `bridge.path` (`tests/test_route.py`); the independent implementation reproduces every archived metric of `results/bridge.json`.

**Oracle (page 8, Theorem).** For fixed `P` and any law of `K`, the expected number of preserved bytes is additive over the tokens `J = [i, j)` of `Q`: `J` can be the unshifted image of `[i, j) ∈ P` (valid when `K ≥ j`) or the shifted image of `[i − 1, j − 1) ∈ P` (valid when `K ≤ i − 1`), never both for `|J| ≥ 2`. An interval recursion over `Q` is therefore exact, with or without a fixed token count (`oracle.best_new`, checked against brute force). It is a relaxation: the optimal `Q` for one transition need not be the `P` of the next.

## 8. BPE tails (pages 13–15)

* **Observation.** The identities `S(n) = (n + 1)/2ⁿ` (order `aa, ab, bb`) and `3/2^{n+1}` (order `aa, bb, ab`) hold exactly for `n ≤ 128` (`tails.check`); their ratio is `2(n + 1)/3`, 22 at `n = 32`.
* **Observation.** For 80 small dictionaries over `{a, b}` (all ordered lists of the four bigrams, and six nested lists, uniform and Markov sources), the exact sequence `S(n)` satisfies a linear recurrence found by Berlekamp–Massey over `Q` and verified on all 64 computed terms. When the prepended letter is drawn with full support, the dominant root modulus equals `max λ(t)` over effective self-pairs in 80/80 dictionaries. For a fixed letter it matches in 135/160 cases; the other 25 have inaccessible cycles, as page 15 warns.
* **Observation.** A repeated dominant root (factor `n` in the tail) appears in 10 dictionaries, all with two effective self-pairs at the same maximal rate and an order that lets the misalignment pass from one run to the next (the "active bridge" of page 13). Two maximal pairs are not sufficient: 34 dictionaries have them with a simple dominant root (for example `aa, bb, ab`). The nested list `ab, ĀĀ, bb` has two distinct roots `±r` (period-2 residues), not a repeated root.
* **Conjecture (page 15).** `lim S(n)^{1/n} = max λ(t)` over effective self-pairs, for one-pass left-to-right BPE on bytes with a strictly positive stationary Markov source and a prepended letter with full support. The sketch on page 15 is not a proof; the observations above are consistent with it and do not establish it. The deterministic counterpart (infinite origin radius exactly when a self-pair is effective, under an ordering condition) is Theorem 12 of Nidhögg (2026), which we do not re-prove.

## 9. What is not proved

* Optimality of the route among all tokenizers; it is optimal within its menu.
* Any statement about language-model quality, latency or caches.
* The tail conjecture of page 15.
* A formal (machine-checked) proof of Lemma 1. No proof assistant was available offline in this environment; the lemma is checked exhaustively up to `n = 8` and on random inputs.
