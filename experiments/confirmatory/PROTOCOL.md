# Confirmatory protocol (frozen before the confirmation corpus is opened)

Date of freeze: 2026-12-26 (UTC). The freeze is the git commit that adds this file; its hash is recorded in `experiments/confirmatory/FREEZE` by the next commit. Nothing in `results/confirmatory/` may be produced before that commit. Every deviation is logged in `docs/deviations.md` with its reason and date. This protocol follows pages 17–18 of the brief.

## 0. What is already observed

The nine AxisForgeBO files (pilot) are observed and are not used for any confirmatory decision. The exploratory results in `results/new/` (theory checks, adversarial comparison on synthetic widths, BPE tails, sessions) are observed. The predictions below are derived from them and from `theory/proofs.md`.

## 1. Questions and hypotheses

**Primary (H1, applied part, page 18).** In real code, at an equal number of tokens per indentation width, does the layered-route policy reduce the mean origin loss D relative to the simple centre?

* Unit: project of the confirmation split.
* Outcome per project p: `Δ_p = meanD_route(p) − meanD_centre(p)` with reference cap `b = 8`, unit insertions of one space at a uniformly random gap of a uniformly random indented line (the pilot's edit model).
* Margin: `δ = 0.25` bytes per edit (less than 5% of the pilot centre mean, 6.35; a smaller gain does not justify a dynamic program).
* Tests (α = 0.05): equivalence by two one-sided t-tests (TOST), i.e. the 90% t-interval of the mean of `Δ_p` lies inside `(−δ, δ)`; superiority by a one-sided paired t-test of `mean Δ_p < 0`. Robustness: percentile bootstrap over projects (10 000 resamples, seed 20261226).
* Prediction: equivalence (|mean Δ| < δ). Reason: in the pilot the route gained 0.037 bytes at `b = 8`, and with widths that are multiples of 4 the centre is optimal among all equal-token segmentations at `b = 4` (`results/new/adversarial`, E1).
* Decision (page 18): equivalence ⇒ the simple centre is the constructive result, the route is a finite oracle, and no empirical superiority of the dynamic program is claimed. Material superiority requires the 95% upper bound below 0 and a point estimate ≤ −δ. Anything else is reported as inconclusive.

**Key secondary (S1).** At `b = 4` and equal tokens, the simple centre reduces mean D relative to the left greedy sweep. Outcome per project: `r_p = 1 − meanD_centre4/meanD_left4` (projects with `meanD_left4 > 0`). Prediction: `mean r > 0` (pilot: 0.3175). Test: one-sided t-test and 95% bootstrap CI. Reported by language.

Hypotheses are tested once. No other quantile, cap or subgroup may be promoted to primary after seeing the data.

## 2. Corpus (pages 17 B and 18)

* **Projects.** The fixed list `experiments/confirmatory/projects.json`: 134 Python distributions from PyPI in 68 families and 108 Rust crates from crates.io in 41 families. A family groups projects by organization or main author, so that no family spans two splits.
* **Versions.** For each project, the latest non-pre-release version whose source archive was uploaded before 2026-12-26T00:00:00Z (PyPI: an `sdist`; crates.io: a non-yanked version). Name, version, upload time, archive URL, archive SHA-256 and declared licence are recorded in `results/confirmatory/manifest.json`. A project with no such archive, or whose download fails, is excluded and listed with the reason.
* **Splits.** Within each language, families are sorted by `sha256("origin-2026-12-26:" + family)`; the first 30% (rounded down) go to *train*, the next 20% (rounded down) to *dev*, the rest to *confirm*. Train fits the BPE vocabulary; dev fits route weights and estimates the variance for the power analysis; confirm is used once for H1 and S1.
* **Files.** Code: `.py` files of Python projects, `.rs` files of Rust projects. Text strata (secondary only): `.md`, `.rst`, `.txt`; structured: `.json`, `.yaml`, `.yml`, `.toml`; Spanish: `msgstr` strings of `.po` files under a `locale/es*` or `es*/LC_MESSAGES` path. Excluded: paths containing `vendor`, `_vendor`, `third_party`, `thirdparty`, `node_modules`, `site-packages`, `.git/`; files over 512 KiB; files containing a NUL byte; files whose mean line length exceeds 200 bytes.
* **Caps.** At most 200 code files per project, taken in order of `sha256(path)`.
* **Bytes and lines.** Files are read as bytes, CRLF is normalized to LF, each byte is one symbol (Latin-1 decoding, as in the pilot). Lines are split on LF; empty lines are dropped.
* **Duplicates.** A file whose normalized bytes already appeared (SHA-256) is dropped; the order is train, dev, confirm, then family, project and path. The confirmation split therefore never repeats a train or dev file.
* No personal data is collected beyond what the public archives contain; only aggregates, hashes and licences are stored in the repository. Archives are cached outside the repository.

## 3. Tokenizers (page 17 D)

* **Byte-level BPE.** The pilot algorithm (`orders.train`: one pass per rule, ties broken by code-point string, no duplicate products) with 256 merges, trained on the code lines of the train split, at most 1.5 MB per language, files in `sha256(path)` order. The implementation in `originlab` must reproduce `orders.train` on test corpora (unit test) before it is used.
* **Native BPE** ("BPE original"): every line encoded whole, canonical orientation (mask 0).
* **Indentation isolation**: the leading run of spaces is tokenized by a run policy, the rest of the line by the BPE. Run vocabulary: runs of 1, 2, 4, 8, 16 spaces.
* **Run policies**: `left_b`, `right_b`, `centre_b` (same multiset as `left_b`, second half reversed), `route_b` (the pilot's layered program over its menu, equal-token filter, weights `w_n = 1 + frequency of width n in dev code lines`, λ = 0, widths 0–33), `units` (one token per space), and the per-transition oracle `best_b` (best pair of segmentations with the same token counts among all compositions with parts {1, 2, 4, 8, 16}; it sees the evaluation widths, so it is a bound, not a policy). `b ∈ {2, 4, 8, 16}`.
* **Reference vocabulary**: a BPE with 1024 merges trained on the same sample (native, descriptive).

## 4. Edit models (page 17 C)

All edits are synthetic: no editing traces exist for this corpus, and none are collected.

1. `unit-uniform` (primary): one space at a uniform gap of the leading run, lines with indentation width 1–32.
2. `unit-start`, `unit-end`, `unit-edges` (half the mass on the two extreme gaps): cursor-law sensitivity.
3. `soft-tab`: four spaces at a gap that is a multiple of 4 (aligned), lines with width multiple of 4.
4. `outside`: duplicate the byte to the left of a uniform gap outside the leading run (seed 20261226, one edit per line), measured on the whole line for native BPE and isolation policies.
5. `global`: a uniform gap over all gaps of a code line (one per line, seed 20261226), duplicating the byte to its left (a space at gap 0); used to weigh how much of the total loss comes from runs.
6. Parity: results of model 1 split by even and odd old width; the 9 → 10 transition is reported on its own.
7. Tabs: lines whose leading run consists of tab characters, one tab inserted at a uniform gap (descriptive; only if at least 1 000 such lines exist in the confirm split).

## 5. Metrics

Per edit: D (old bytes whose token does not survive, measured on the whole line), number of invalidated fragments (maximal groups of consecutive lost old tokens), length of the contiguous window that would need rebuilding (from the first to the last lost token, in bytes), tokens before and after. Per project: means over lines (each line weighted equally, gaps uniform within a line), `Pr[D ≥ 8]`, mean worst gap. Global: tokens per byte; share of bytes in leading runs; share of `global` edits that fall in a leading run; share of total D contributed by them.

## 6. Power (page 18)

Before the confirmation split is analysed, the standard deviation of `Δ_p` is estimated on the dev projects. The number of projects needed for TOST with margin δ, α = 0.05 and power 0.8 is computed (normal approximation, `n = 2 (z_{0.95} + z_{0.9})² σ² / δ²` adjusted for the expected `|mean Δ|` from dev) and written to `results/confirmatory/power.json`. If the confirmation split has fewer projects, equivalence is reported as underpowered. The confirmation split is not enlarged after this step.

## 7. Equal-budget studies (task 5)

* **Equal tokens.** H1 and S1 compare policies at the same number of tokens per width. The full frontier (tokens against D for every policy and every `b`) is reported so that no reference cap is chosen after the fact.
* **Equal compute.** The orientation search of page 12, rebuilt on the new corpus: the BPE's effective self-pairs ranked by merge order (at most 8), all `2^k` orientation plans scored on dev lines (at most 20 000, `sha256` order) with the pilot loss `J = tokens/byte + 0.20·Pr(R ≥ 8) + 0.01·E[R]`. Methods with the same number of evaluations (4, 8, 16) and 64 seeds: random search, the one-bit-flip sweep, and the AxisForgeBO GP (ExactGP + expected improvement from the pinned commit `80013bc`, settings of `src/search.py`). CPU time per method is recorded, including model fitting. The plan selected by each method at 16 evaluations is scored once on the confirm split. Prediction: the GP is not better than the one-bit sweep (pilot).

## 8. Engineering (page 17 A and E)

An incremental token index over whole files: tokens with absolute offsets and byte provenance; per-line re-tokenization after an edit; line offsets kept in a Fenwick tree (deferred offsets) or rewritten eagerly; a full re-tokenization as reference. For random edits (seed 20261226) the index must give exactly the IDs and offsets of a full reconstruction with the same policy (checked on every edit). Reported: CPU and wall time per edit (percentiles 50, 95, 99), peak memory (`tracemalloc`), bytes re-read, allocated blocks, and the cost of building a policy table versus applying it. Same language (Python 3.12) and optimization level for all variants. Sparse versus contiguous updates: the number of fragments and the contiguous window per edit.

## 9. Statistics

Unit: project. Language strata reported separately (Python, Rust); the primary test pools both. All projects of the confirm split that pass the inclusion rules count; none is removed for its result. Two-sided intervals unless stated. Multiplicity: H1 and S1 are tested at α = 0.05 each; every other result is descriptive. All seeds, failed runs and exit codes are kept in `results/confirmatory/runs.jsonl`.

## 10. What would change the article (page 18)

| Finding | Decision |
|---|---|
| The simple centre ties | Present it as the constructive result; the route is a finite oracle; no empirical superiority of the dynamic program. |
| D falls but latency rises | Limit the conclusion to origin stability; report the contiguous cost, memory and update operations. |
| Runs are scarce | Quantify their weight and the global difference; point to applications where provenance has explicit value. |
| The spectral rate fails | Isolate the minimal dictionary and source; keep the verified binary identities; withdraw the generalization. |
| Prior priority exists | Reformulate as a new bound, construction or evaluation if the difference is material; otherwise deliver a critical reproduction. |

The optional extension to language models (page 18) is not run: it requires training models from scratch and is out of scope for this environment.
