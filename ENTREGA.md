# ORIGIN · Entrega

Trabajo realizado sobre el encargo de `START_HERE.md` y del PDF *El precio de olvidar el cursor* (26 dic 2026). El prototipo entregado (`src/*.py`, las seis tablas de `results/*.json`, `results/source.json` y el PDF) no se ha modificado: sus huellas están en `experiments/reference_sha256.txt` y las comprueba la puerta de calidad.

## Resultado en una frase

Cualquier tokenizador determinista y sin estado pierde, en media, al menos del orden de (1 − α)²·n/4 bytes de procedencia por inserción en una racha de n símbolos iguales. Una política con dos extremos anclados y centro literal alcanza esa frontera. Unos pocos bits sobre el cursor la dividen por M en una edición, pero solo persisten si se guarda estado. Y con estado basta O(b) por edición. En código real (119 proyectos, protocolo congelado), aislar la sangría y centrar sus tokens reduce la pérdida un 26 % a igual número de tokens. La programación dinámica añade un 3 %, dentro del margen de equivalencia fijado de antemano.

## Estado por fase

| Fase | Estado | Dónde |
|---|---|---|
| 1. Reproducir el piloto | Hecho. `verify.py` y la repetición completa con AXISFORGE3D en `80013bc` coinciden con las seis tablas | `docs/run_log.md`, `experiments/logs/` |
| Hook de calidad | Hecho. PreToolUse protege el prototipo, Stop y pre-commit ejecutan la puerta | `.claude/settings.json`, `.claude/hooks/`, `.githooks/`, `scripts/quality_gate.sh` |
| 2. Afirmaciones y demostraciones | Hecho. 46 afirmaciones con hipótesis, prueba, fuente y estado | `docs/claims.md`, `theory/proofs.md` |
| 3. Bibliografía | Hecho. Las 9 referencias de la pág. 19 verificadas, 15 añadidas y búsqueda de prioridad documentada | `docs/bibliography.md`, `paper/references.bib` |
| 4. Referencia independiente y controles | Hecho. Tres implementaciones de D, pruebas con semillas fijas, espacio completo de políticas, oráculo, sesiones | `src/originlab/`, `tests/`, `results/new/` |
| 5. Ensayo externo | Hecho. Protocolo congelado, 242 proyectos, igual número de tokens, igual cómputo, ingeniería | `experiments/confirmatory/`, `results/confirmatory/` |
| 6. Manuscrito | Hecho. Artículo en inglés (14 págs.), PDF y fuente LaTeX | `paper/manuscript.pdf`, `paper/manuscript.tex`, `paper/sections/` |

## Comando exacto de reproducción

Desde la raíz, con Python 3.12:

```bash
python -B src/verify.py                                   # prototipo (5 s)
python -B -m unittest discover -s tests -t .              # pruebas nuevas (~2 min)
scripts/quality_gate.sh                                   # puerta de calidad (10 s)
```

La repetición completa del piloto y del ensayo confirmatorio necesitan NumPy 2.3.5 y SciPy 1.17.0, además de red para descargar el corpus. Los pasos y sus tiempos están en el apéndice B del artículo y en `docs/run_log.md`. El ensayo confirmatorio se ejecuta así:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B experiments/confirmatory/fetch.py
python -B experiments/confirmatory/analyze.py prepare
python -B experiments/confirmatory/orient_search.py prepare
python -B experiments/confirmatory/analyze.py confirm
python -B experiments/confirmatory/orient_search.py confirm
python -B experiments/confirmatory/engineering.py
python -B experiments/confirmatory/report.py
paper/build.sh
```

## La afirmación más fuerte que se sostiene

**Teorema (lema de incompatibilidad y frontera).** Para cualquier segmentador determinista sin estado y dos huecos i ≤ j de una racha, D(i) + D(j) ≥ u(j) − u(i). De ahí salen cotas exactas de la media, el peor caso, los cuantiles y las colas, y la frontera conjunta con la compresión (α = (bc − 1)/(b − 1)). La construcción de dos extremos anclados la alcanza salvo en t = 0, caso que queda caracterizado. Hay demostración completa, comprobación exhaustiva hasta n = 8 y pruebas aleatorias hasta n = 300.

En lo empírico, la afirmación más fuerte es S1: el centro simple reduce la pérdida un 26,2 % (IC 95 % 25,3–27,0 %) frente al barrido izquierdo a igual número de tokens, en 119 proyectos de confirmación.

## La mejor alternativa simple

**El centro simple.** Se aísla la sangría inicial, se toman los mismos tokens que el barrido izquierdo y se invierte la segunda mitad. Con b = 4 está a un 0,2 % del óptimo entre todas las segmentaciones con igual número de tokens. La programación dinámica solo gana un 3 % con b = 8, y ese 3 % es equivalente según el protocolo. Tres matices:

- Si el cursor escribe al final de la sangría, el barrido izquierdo es casi perfecto. La ruta optimizada para cursor uniforme es entonces la peor.
- Con tabulación blanda (4 espacios en posiciones múltiplo de 4), cualquier segmentación de la sangría en tokens alineados de hasta 4 espacios no pierde nada. Lo predice el lema para bloques.
- Si se puede guardar estado, una política tipo árbol B pierde unos 6 bytes por edición, sea cual sea la longitud de la racha.

## Resultados negativos y correcciones

- **GP de AxisForgeBO.** No supera al azar en el piloto, y en el corpus nuevo es el peor de los tres métodos a 16 evaluaciones. El barrido de inversiones de un bit encuentra el óptimo en 2 o 3 evaluaciones.
- **Programación dinámica.** No es materialmente superior al centro simple (H1: equivalencia).
- **Correcciones al PDF.**
  - Faltaban los corchetes de suelo y techo en las cotas de las págs. 4 y 7.
  - «En t = 0 la cota solo es inferior» queda precisado: limsup Pr[D > 0] = 1 para toda familia con c < 1.
  - La construcción con M opciones y s > 0 exige poner la racha de bytes sueltos en un centro de cuantización.
  - `geometry.edge_plan` redondea en coma flotante y falla con α no diádico. No afecta a las tablas del piloto.
- **Conjetura de la pág. 15** (tasa de las colas de BPE). Coincide en 80 de 80 diccionarios pequeños, pero no está demostrada y sigue siendo conjetura.
- **Prioridad.** No se acredita. El fenómeno (las regiones periódicas no admiten anclaje local) es conocido. Los criterios deterministas de radio infinito son de Nidhögg (2026). El valor 1/(4M) es cuantización escalar clásica.

## Pruebas que fallaron durante el trabajo

Al cierre no falla ninguna prueba. Durante el desarrollo fallaron estas, y quedan documentadas en los commits:

- Dos expectativas mal planteadas en las propias pruebas: los valores de D en el ejemplo (4,4) → (4,1,4) y un umbral de holgura inventado.
- La primera construcción con M opciones y s > 0, que fallaba por un factor 1,7.
- La pérdida supuesta del árbol B, que era incorrecta.
- En el ensayo, una ejecución por choque de nombres de módulo (registrada en `runs.jsonl`) y una descarga detenida por lentitud.

## Lo que no se hizo

- La extensión a modelos de lenguaje (pág. 18), que exige entrenar modelos desde cero.
- La verificación formal del lema con un asistente de demostraciones, porque no había ninguno disponible sin red.
- Trazas reales de edición: todas las ediciones son sintéticas. No había trazas autorizadas.
- La integración con InfinityCode.

## Pregunta de la pág. 20

¿Puede un lector reconstruir el resultado sin confiar en el GP, sin confundir posiciones con IDs y sin atribuir al modelo de lenguaje propiedades que solo se midieron en la segmentación? Sí:

- Ningún resultado depende del GP.
- D se define sobre posiciones de bytes, y una prueba muestra explícitamente que la distancia entre secuencias de IDs no la sustituye.
- El artículo no afirma nada sobre la calidad, la latencia o la caché de un modelo.

## Decisiones pendientes del autor

- Autoría y declaración de asistencia por IA (el borrador incluye una).
- Licencia del repositorio y revista o sede.
- Si el repositorio y el artículo se hacen públicos.

No se ha publicado ni enviado nada; solo se ha subido a la rama `claude/great-einstein-9wyl4a`.
