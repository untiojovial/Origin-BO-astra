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
