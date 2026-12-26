# Desviaciones del protocolo confirmatorio

Cada desviación de `experiments/confirmatory/PROTOCOL.md` se anota aquí con fecha (UTC), qué cambió, por qué y si ocurrió antes o después de abrir el corpus de confirmación.

| Fecha | Desviación | Motivo | ¿Antes de abrir confirm? |
|---|---|---|---|
| 2026-12-26 | El oráculo por transición `best_b` se calcula solo para b ∈ {4, 8, 16}, no para b = 2 | Con b = 2 el número de composiciones con igual número de tokens crece a cientos de miles por anchura (385 568 para n = 28); no cabe en el presupuesto de cómputo | Sí |
| 2026-12-26 | El modelo `soft-tab` usa anchuras múltiplo de 4 entre 4 y 28, no hasta 32 | Las tablas de la ruta terminan en la anchura 33 (protocolo, sección 3) y la inserción de 4 espacios necesita la anchura w + 4 | Sí |
| 2026-12-26 | En el modelo `global`, un espacio insertado en el hueco 0 de una línea sin sangría cuenta como edición de racha | Aclaración: crea una racha de espacios; el protocolo no lo especificaba | Sí |
| 2026-12-26 | `experiments/confirmatory/search.py` renombrado a `orient_search.py` | Chocaba con `src/search.py` del prototipo al importar; la ejecución fallida queda en `runs.jsonl` | Sí |
