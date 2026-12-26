# Appendix B. Reproduction

Everything runs from the repository root with the Python standard library, except where NumPy and SciPy are noted (Python 3.12.3, NumPy 2.3.5, SciPy 1.17.0, one BLAS thread).

| Step | Command | Time |
|---|---|---|
| Prototype checks | `python -B src/verify.py` | 5 s |
| Pilot replay (needs AXISFORGE3D at `80013bc`) | `python -B src/verify.py <path>/axisforge_bo` | 19 s |
| Unit and property tests | `python -B -m unittest discover -s tests -t .` | 2 min |
| Quality gate (hashes, verify, fast tests, JSON) | `scripts/quality_gate.sh` | 10 s |
| Adversarial policy comparison | `python -B experiments/adversarial/run.py` | 20 s |
| Exact BPE tails | `python -B experiments/tails/run.py 64` | 1 s |
| Sessions | `python -B experiments/sessions/run.py` | 5 s |
| Corpus download (network) | `python -B experiments/confirmatory/fetch.py` | 10 min |
| Preparation (train, dev) | `python -B experiments/confirmatory/analyze.py prepare` | 9 min |
| Orientation search | `python -B experiments/confirmatory/orient_search.py prepare`, then `confirm` | 2 × 4 min |
| Confirmation (once) | `python -B experiments/confirmatory/analyze.py confirm` | see log |
| Engineering | `python -B experiments/confirmatory/engineering.py` | see log |
| Report and figures | `python -B experiments/confirmatory/report.py`; `python -B paper/figures/make_figures.py` | 10 s |
| Manuscript | `paper/build.sh` (pandoc 3.1, Chromium) | 10 s |

The protocol was frozen in commit `e2c7d83` and the analysis code in commit `9c166b1`, before any metric of the confirmation split was computed. Deviations are listed in `docs/deviations.md`; failed runs and exit codes in `results/confirmatory/runs.jsonl`. The corpus manifest records the version, upload time, archive SHA-256 and licence of each project; the archives are not redistributed.
