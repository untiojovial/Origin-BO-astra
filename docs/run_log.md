# Registro de ejecución

Cada entrada indica fecha (UTC), comando exacto, entorno, código de salida y dónde quedó la salida. Las salidas completas están en `experiments/logs/`. El prototipo entregado no se modifica: sus huellas SHA-256 están en `experiments/reference_sha256.txt` y las comprueba `scripts/quality_gate.sh`.

## Entorno

| Elemento | Valor |
|---|---|
| Sistema | Ubuntu 24.04.5 LTS, Linux 6.18.44 x86_64, 4 vCPU Intel Xeon 2.10 GHz, 15 GiB |
| Python local | 3.12.3 (`python3.12`) y 3.13.18 (`python3`, por defecto en el contenedor) |
| Entorno de repetición | venv en `/home/user/.venv-origin`: Python 3.12.3, numpy 2.3.5, scipy 1.17.0 |
| Diferencia con el piloto | El README pide Python 3.12.16; aquí hay 3.12.3. NumPy y SciPy coinciden. |
| Hilos BLAS/OpenMP | `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` |
| Git | 2.43.0 |
| Referencia AxisForgeBO | `untiojovial/AXISFORGE3D` en `80013bcb260dbbb6e6b620f115a441e8cc020015` (2026-11-27), clon de solo lectura en `/home/user/untiojovial/axisforge3d` |

Los nueve identificadores de objeto Git de `axisforge_bo/{models,acquisitions,optimizer,evaluation,space,context,archive,heteroscedastic,deep_gp}.py` coinciden con `results/source.json`.

## 2026-12-26 · Fase 1: reproducción del piloto

| # | Comando | Python | Salida | Registro |
|---|---|---|---|---|
| 1 | `python3.12 -B src/verify.py` | 3.12.3 | 0 | `experiments/logs/2026-12-26_verify_local_py312.txt` |
| 2 | `python3 -B src/verify.py` | 3.13.18 | 0 | `experiments/logs/2026-12-26_verify_local_py313.txt` |
| 3 | `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/user/.venv-origin/bin/python -B src/verify.py /home/user/untiojovial/axisforge3d/axisforge_bo` | 3.12.3 + numpy 2.3.5 + scipy 1.17.0 | 0 | `experiments/logs/2026-12-26_replay_full.txt` |

Resultado de (3): `Full replay matches the six result files.` en 18,5 s de pared. Las seis tablas (`manifest`, `development`, `audit`, `stress`, `bridge`, `search`) coinciden exactamente al comparar los JSON.

Observaciones de la repetición que no aparecen en el PDF:

- El barrido de inversiones de un bit (`flips`) alcanza el óptimo en su segunda consulta (índice 128 = `RLLLLLLL`) para las 64 semillas. Con 4, 8 y 16 consultas su brecha es 0 y acierta 64/64. El GP acierta 19, 26 y 31 de 64, y el azar 19, 30 y 44. El PDF (pág. 12) solo compara GP con azar.
- Las brechas del azar a 8 y 16 consultas difieren de las impresas por `verify.py` en el último dígito (`0.0030897448030018093` frente a `0.003089744803001837`), porque una usa `numpy.mean` y otra `statistics.mean`. No afecta a las tablas guardadas.

## Puerta de calidad

`scripts/quality_gate.sh` comprueba las huellas del prototipo, ejecuta `src/verify.py`, la batería rápida de `tests/` y la sintaxis de los JSON. La invocan:

- el hook `Stop` de Claude Code (`.claude/settings.json` → `.claude/hooks/stop_quality_gate.sh`), que bloquea una vez el final de turno si algo falla;
- el hook `PreToolUse` (`.claude/hooks/protect_reference.py`), que rechaza ediciones con herramientas de archivo sobre el prototipo protegido;
- el hook `pre-commit` de git en `.githooks/` (se activa con `scripts/install_git_hooks.sh`).

## 2026-12-26 · Fases 2–4: teoría, referencia independiente y análisis exploratorio

| # | Comando | Python | Salida | Registro / resultado |
|---|---|---|---|---|
| 4 | `python3 -B -m unittest discover -s tests -t .` | 3.13 | 0 | Batería completa (~100 s); versión rápida en la puerta de calidad |
| 5 | `python3 -B experiments/adversarial/run.py` | 3.13 | 0 | `experiments/logs/2026-12-26_adversarial_full.txt`, `results/new/adversarial/` |
| 6 | `/home/user/.venv-origin/bin/python -B experiments/tails/run.py 64` | 3.12 + numpy | 0 | `experiments/logs/2026-12-26_tails_recurrences.txt`, `results/new/tails/` |
| 7 | `python3 -B experiments/sessions/run.py` | 3.13 | 0 | `results/new/sessions/` |
| 8 | `python3 -B experiments/theory/tightness.py` | 3.13 | 0 | `results/new/theory/tightness.json` |

## 2026-12-26 · Fase 5: ensayo confirmatorio

Protocolo congelado en `e2c7d83` (12:10 UTC); código de análisis congelado en `9c166b1` (12:40 UTC), antes de calcular ninguna métrica de la división de confirmación.

| # | Comando | Salida | Registro |
|---|---|---|---|
| 9 | `/home/user/.venv-origin/bin/python -B experiments/confirmatory/fetch.py` (primer intento detenido por lentitud en la extracción; corregido y repetido) | 0 | `experiments/logs/2026-12-26_fetch.txt` |
| 10 | `… analyze.py prepare` | 0 | `experiments/logs/2026-12-26_prepare.txt` (8 min 48 s) |
| 11 | `… search.py prepare` (fallo de importación por choque de nombres) | 1 | `experiments/logs/2026-12-26_search_prepare_failed_import.txt` |
| 12 | `… orient_search.py prepare` | 0 | `experiments/logs/2026-12-26_search_prepare.txt` |
| 13 | `… analyze.py confirm` (ejecución única) | 0 | `experiments/logs/2026-12-26_confirm.txt` (21 min 40 s) |
| 14 | `… orient_search.py confirm` | 0 | `experiments/logs/2026-12-26_search_confirm.txt` |
| 15 | `… engineering.py` (CPU sin otras cargas) | 0 | `experiments/logs/2026-12-26_engineering.txt` (9 min) |
| 16 | `… report.py`; `paper/figures/make_figures.py`; `paper/build.sh` | 0 | `results/confirmatory/summary.md`, `paper/manuscript.pdf` |

Todas las etapas, incluidas las fallidas, constan en `results/confirmatory/runs.jsonl`. Con `…` se abrevia `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/user/.venv-origin/bin/python -B experiments/confirmatory/`. El corpus se guarda en `/home/user/origin-cache` (fuera del repositorio; 416 MB).
