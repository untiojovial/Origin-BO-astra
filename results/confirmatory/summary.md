# Confirmatory study: results

Projects analysed: 119 (68 Python, 51 Rust). Unit insertion of one space at a uniform gap of the leading indentation (widths 1-32), mean over lines per project, then over projects.

## Primary hypothesis H1 (route8 − centre8, equal tokens)

- mean difference -0.166 bytes per edit; 90% CI [-0.183, -0.150]; 95% CI [-0.186, -0.147]; bootstrap 95% [-0.187, -0.147]
- SD 0.108; projects with exactly zero difference: 7
- one-sided p (route better): 3.11e-33; margin ±0.25
- equivalent (90% CI inside ±δ): **True**; materially superior: **False**
- Python: {"mean": -0.1739378362427864, "lo95": -0.19775343755558883, "hi95": -0.15012223492998394}; Rust: {"mean": -0.15635296566654033, "lo95": -0.1903712298781929, "hi95": -0.12233470145488776}

## Key secondary S1 (1 − centre4/left4)

- projects 119; mean relative reduction 0.262; 95% CI [0.253, 0.270]; bootstrap [0.253, 0.270]; one-sided p 0
- Python: {"mean": 0.28086512883660786, "lo95": 0.2712358322259005, "hi95": 0.29049442544731524}; Rust: {"mean": 0.23589452399288469, "lo95": 0.22370234363887193, "hi95": 0.24808670434689745}

## Descriptive: all policies (mean over projects)

| policy | mean D (uniform) | start | end | edges | Pr[D≥8] | mean worst |
|---|---|---|---|---|---|---|
| units | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| left2 | 4.499 | 8.133 | 0.004 | 4.284 | 0.214 | 8.133 |
| right2 | 4.499 | 0.004 | 8.133 | 4.284 | 0.214 | 8.133 |
| centre2 | 2.684 | 4.074 | 4.063 | 3.376 | 0.033 | 4.074 |
| route2 | 2.684 | 4.063 | 4.074 | 3.376 | 0.033 | 4.074 |
| left4 | 5.363 | 8.133 | 0.008 | 4.717 | 0.323 | 8.133 |
| right4 | 5.363 | 0.008 | 8.133 | 4.717 | 0.323 | 8.133 |
| centre4 | 3.929 | 5.256 | 2.894 | 4.002 | 0.104 | 5.256 |
| route4 | 3.923 | 2.895 | 5.247 | 3.997 | 0.103 | 5.247 |
| left8 | 6.341 | 8.133 | 0.012 | 5.207 | 0.488 | 8.133 |
| right8 | 6.341 | 0.012 | 8.133 | 5.207 | 0.488 | 8.133 |
| centre8 | 5.668 | 6.826 | 1.616 | 4.945 | 0.494 | 6.826 |
| route8 | 5.502 | 1.521 | 6.624 | 4.787 | 0.488 | 6.624 |
| left16 | 6.702 | 8.133 | 0.015 | 5.388 | 0.489 | 8.133 |
| right16 | 6.702 | 0.015 | 8.133 | 5.388 | 0.489 | 8.133 |
| centre16 | 6.176 | 7.289 | 0.910 | 5.138 | 0.489 | 7.289 |
| route16 | 6.142 | 0.911 | 7.237 | 5.108 | 0.489 | 7.237 |
| best4 | 3.921 | 0.008 | 0.008 | 3.976 | — | — |
| best8 | 5.502 | 0.011 | 0.011 | 4.787 | — | — |
| best16 | 6.142 | 0.015 | 0.015 | 5.108 | — | — |
| native256 (whole line) | 7.869 | 8.705 | 1.376 | 6.455 | 0.622 | 8.705 |
| native1024 (whole line) | 9.234 | 9.657 | 4.878 | 8.251 | 0.670 | 9.657 |

## Tokens (sum over confirm projects, per byte of code)

- native BPE 256: 0.5096; native BPE 1024: 0.3894
- isolated indentation with left4 (+ BPE 256 on the rest): 0.5373
- isolated indentation with left8 (+ BPE 256 on the rest): 0.5201
- isolated indentation with left16 (+ BPE 256 on the rest): 0.5174
- isolated indentation with units (+ BPE 256 on the rest): 0.6783
- share of code bytes in leading spaces: 0.1884

## Fragments and contiguous window (native BPE 256, run edits, uniform gaps)

- mean invalidated fragments 0.893; mean window 7.869 bytes

## Soft tab (4 spaces at aligned gaps)

| policy | mean D |
|---|---|
| left4 | 0.000 |
| centre4 | 0.000 |
| route4 | 0.000 |
| left8 | 5.779 |
| centre8 | 5.449 |
| route8 | 5.449 |
| units | 0.000 |
| native256 | 8.694 |

## Parity of the old width (uniform gaps)

| policy | even widths | odd widths |
|---|---|---|
| left4 | 5.354 | 7.235 |
| centre4 | 3.921 | 5.533 |
| route4 | 3.916 | 5.381 |
| left8 | 6.331 | 8.508 |
| centre8 | 5.659 | 7.464 |
| route8 | 5.494 | 7.113 |

Lines with odd width: 10600 of 1866881; width 9 (transition 9 → 10): 2024 lines.

## Global and outside edits (one sampled gap per line)

| model | tokenizer | mean D | share of D from run edits |
|---|---|---|---|
| global | native256 | 3.594 | 0.645 |
| global | centre4 | 2.284 | 0.488 |
| global | left4 | 2.773 | 0.571 |
| outside | native256 | 1.618 | 0.000 |
| outside | centre4 | 1.528 | 0.000 |
| outside | left4 | 1.528 | 0.000 |

Share of `global` edits that fall in a leading run: 0.287.

## Equal compute: orientation search (16 evaluations, 64 seeds)

Dev table: 256 plans, 128 distinct losses, optimum RRLLLLLL. CPU for 64 seeds: random 0.009 s, gp 0.373 s, flips 0.001 s; full table 209 s.

| method | dev gap @4 | @8 | @16 | hits @16 |
|---|---|---|---|---|
| random | 0.01030 | 0.00282 | 0.00045 | 3/64 |
| gp | 0.01030 | 0.00277 | 0.00195 | 3/64 |
| flips | 0.00000 | 0.00000 | 0.00000 | 64/64 |

Confirm (20000 lines): optimum RRLLLLLL.

| method | mean confirm J | mean regret | distinct plans |
|---|---|---|---|
| random | 0.52439 | 0.00056 | 29 |
| gp | 0.52521 | 0.00138 | 34 |
| flips | 0.52383 | 0.00000 | 1 |

## Engineering (incremental index)

Documents: 20; edits per document: 300. Verification against full reconstruction: native256/fenwick: 6000 edits, 0 mismatches; native256/eager: 6000 edits, 0 mismatches; centre4/fenwick: 6000 edits, 0 mismatches; centre4/eager: 6000 edits, 0 mismatches

| tokenizer / mode | wall p50 µs | p95 | p99 | CPU p50 µs | bytes re-read p50 | writes p50 | peak extra memory (B) |
|---|---|---|---|---|---|---|---|
| native256/fenwick | 70 | 105 | 124 | 70 | 34 | 17 | 42320 |
| native256/eager | 216 | 748 | 1108 | 216 | 34 | 4256 | 70314 |
| native256/full | 6702 | 30574 | 45282 | 6709 | 18926 | 9514 | 1081234 |
| centre4/fenwick | 44 | 68 | 86 | 44 | 34 | 18 | 42138 |
| centre4/eager | 219 | 763 | 1140 | 219 | 34 | 4455 | 70154 |
| centre4/full | 5538 | 24764 | 39641 | 5541 | 18926 | 9959 | 1102171 |

| tokenizer | mean D | mean fragments | share with ≥ 2 fragments | mean window | mean window − D |
|---|---|---|---|---|---|
| native256 | 5.23 | 0.734 | 0.000 | 5.23 | 0.00 |
| centre4 | 3.00 | 0.729 | 0.000 | 3.00 | 0.00 |

Route table (b = 8): build 0.02 s CPU once; lookup 0.017 µs; simple centre computed on the fly 0.77 µs; table of 34 widths and 105 tokens.
