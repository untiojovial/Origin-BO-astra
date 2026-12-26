# Registro de afirmaciones

Estados: **Teorema** (demostración completa en `theory/proofs.md`), **Verificado** (cálculo exacto o enumeración exhaustiva, sin demostración general), **Medido** (resultado empírico, con su alcance), **Conjetura**, **Corregido** (la afirmación del PDF necesitaba un cambio), **Negativo** (no se sostiene o el método no gana). La palabra teorema se reserva para pruebas completas. «Pág.» remite al PDF de encargo.

## Teoría de una transición

| ID | Afirmación | Hipótesis | Fuente | Estado | Prueba o contraejemplo | Alcance |
|---|---|---|---|---|---|---|
| C1 | D(i) + D(j) ≥ \|u(i) − u(j)\| | Tokenizador determinista sin estado; P y Q particiones; cualquier vocabulario | Pág. 4 | Teorema | `theory/proofs.md` §2, Lema 1. Exhaustivo n ≤ 8 y aleatorio hasta n = 300 (`tests/test_lemma.py`). El prototipo comprobaba solo la forma débil \|i − j\| − s | Inserción de un byte en una racha unaria |
| C2 | Inserciones en bordes y en el interior de un token | Igual que C1 | Pág. 4 (auditoría) | Verificado | Interior: siempre se pierde (O1). Borde j = k: solo sirve la imagen sin desplazar; borde i = k: solo la desplazada (`test_touching_and_interior`). Desglose por categorías (interior, toca k, resto, unitarios, borde de racha) en `provenance.breakdown`, cuya suma coincide con D | Idem |
| C3 | N(r) ≤ mín(n + 1, s + 2r + 1) | C1 | Pág. 4 | Teorema | Corolario 2 | Idem |
| C4 | Media ≥ ⌊(m + 1)²/4⌋/(n + 1); peor ≥ ⌈m/2⌉; cola y cuantil | C1, K uniforme | Pág. 4 | Teorema; **Corregido** (tipografía) | Corolario 3. El PDF perdió los corchetes de suelo y techo al componerse | Idem |
| C5 | La cota media es casi alcanzable para n pequeño | n ≤ 8 | — | Verificado | Holgura ≤ 5 bytes sumados sobre huecos (`results/new/theory/tightness.json`) | n ≤ 8 |
| C6 | La misma prueba vale para una racha dentro de un texto fijo, contando solo los bytes de la racha | Huecos de la racha | Pág. 4 | Teorema | Observación 5; `test_run_inside_text` con tokens que cruzan el borde | Texto L a^n R |
| C7 | Con cursor no uniforme se conserva el recuento pero cambia su interpretación; E[D] ≥ Σ mín(F, 1 − F) | Cualquier ley de K | Págs. 4 y 8 | Teorema | Proposición 6. Con K uniforme coincide exactamente con C4 para todo n < 90 y s ≤ n | Una transición |
| C8 | α = (bc − 1)/(b − 1); cotas límite (1 − α)²/4, (1 − α)/2, (q − α)/2, 1 − α − 2t; tabla b = 8, c = 1/8: 0,25 / 0,50 / 0,475 / 0,60 | Tokens de longitud ≤ b, limsup T/n ≤ c | Pág. 5 | Teorema | Teorema 7; valores exactos en `test_limits` | Asintótico, K uniforme |
| C9 | Para alcanzar las cotas basta disponer de a y a^b | Política libre | Pág. 5 | Teorema | La construcción del Teorema 8 solo usa esas dos longitudes | — |
| C10 | Dos extremos anclados y centro literal alcanzan media, cuantiles y colas para t > 0; \|D − d\| ≤ 4b | α racional, b fijo | Pág. 6 | Teorema | Teorema 8: fórmula exacta si h no cambia (comprobada n < 200), exceso ≤ 2b en los saltos; \|D − d\| ≤ 4b para b ∈ {2, 3, 4, 8}, ocho α (incl. 1/3 y 7/10), n < 600 | — |
| C11 | Prueba numérica n = 4096, b = 8, α = 0: media 0,250915, máximo 0,5 | — | Pág. 6 | Verificado | Reproducido | — |
| C12 | Excepción en t = 0 | c < 1 | Pág. 6 | Teorema; **Corregido** (precisión) | Proposición 9: limsup Pr[D > 0] = 1 para toda familia con c < 1; la construcción alcanza 1 − α solo como liminf. «En t = 0 la cota solo es inferior» queda así precisado | — |
| C13 | Redondeo de h en el prototipo | — | `src/geometry.py` | **Corregido** | Con α no diádico el cálculo en coma flotante baja un bloque (α = 0,3, b = 2, n = 360). Las tablas del piloto usan α diádicos y no cambian. `originlab` usa fracciones (`test_float_edge_plan_differs_for_non_dyadic_alpha`) | — |
| C14 | Con M opciones: N* ≤ s + M(2r + 1); media ≥ 1/(4M), peor ≥ 1/(2M) | Selector que conoce k; P fija; una transición | Pág. 7 | Teorema; ampliado | Teorema 10, generalizado a s > 0: (1 − α)²/(4M) y (1 − α)/(2M); 73 533 menús de dos y pruebas aleatorias con M = 2, 3 | Una transición |
| C15 | Construcción que alcanza 1/(4M) | n múltiplo de 2bM | Pág. 7 | Teorema; **Corregido** (para s > 0) | La racha de bytes sueltos debe estar en un centro de cuantización; nuestro primer intento la dejaba en u = m/2 y fallaba por un factor 1,7 con M par (`test_general_s`). Tabla 0,250915 / 0,125885 / 0,063370 / 0,032112 reproducida | — |
| C16 | «Un bit reduce a la mitad el límite» | Una transición, P fijada | Pág. 7 | Teorema | Corolario de C14. El valor 1/(4M) es el error absoluto medio clásico de la cuantización uniforme (Gersho y Gray 1992): solo la reducción es propia | Una transición |
| C17 | Información lateral para una transición frente a muchas ediciones | — | Pág. 7, tarea 2 | Teorema | Proposición 11: volver a la forma canónica cuesta al menos la pérdida canónica (subaditividad). La ventaja solo persiste si se guarda el estado, y entonces el lector necesita el índice de cada edición | Sesiones |
| C18 | Con estado e información completa, E[D] ≥ Σ\|I\|(\|I\| − 1)/(n + 1) ≥ (n²/T − n)/(n + 1); una política tipo árbol B tiene D ≤ b | — | Nuevo | Teorema + Medido | Proposición 12. Sesiones simuladas (b = 8): 6,0 bytes por edición a 0,175 tokens/byte frente a 0,25 n de la mejor canónica (`results/new/sessions`) | Racha unaria, cursor uniforme |

## Algoritmos

| ID | Afirmación | Hipótesis | Fuente | Estado | Prueba o contraejemplo | Alcance |
|---|---|---|---|---|---|---|
| C19 | La programación dinámica por capas es exacta dentro del menú | Pérdida aditiva por pares de capas | Pág. 9 | Teorema | §7; implementación independiente igual a `bridge.path` y a la enumeración exhaustiva; reproduce todas las métricas de `results/bridge.json` | No es óptima entre todos los tokenizadores |
| C20 | Menú del piloto: 1 258 estados y 65 672 aristas | — | Pág. 9 | Verificado | Salida de `bridge.main` en la repetición completa | — |
| C21 | El oráculo de intervalos es exacto | P fija, cualquier ley de K | Pág. 8 | Teorema | §7; igual a la fuerza bruta para n ≤ 7, con y sin número de tokens fijo | Relajación: no es una política consistente |
| C22 | El menú del piloto contiene el óptimo del espacio completo a igual número de tokens | Partes {1, 2, 4, 8, 16}, anchuras consecutivas ≤ 20 | Nuevo | Medido (exploratorio) | E2: ruta del menú = ruta completa para b = 4 y 8 con las tres leyes de cursor; con b = 2 y cursor en los bordes el espacio completo gana (2,784 frente a 2,859) | Rachas sintéticas |

## Piloto con código Python (nueve archivos de AXISFORGE3D)

| ID | Afirmación | Hipótesis | Fuente | Estado | Prueba o contraejemplo | Alcance |
|---|---|---|---|---|---|---|
| C23 | Tabla de orientaciones: 4 611 tokens; 9,886 / 0,010 al anteponer; 0,327 / 0,436 al duplicar; 165 casos ≥ 8 bytes frente a 0 | BPE de 192 fusiones del piloto | Pág. 10 | Verificado (repetición) | `results/audit.json` repetido exactamente desde AXISFORGE3D en 80013bc | Exploratorio, 202 líneas |
| C24 | 180 líneas con sangría par; invertir la regla de dos espacios: 11,083 → 0 al inicio, 3,661 → 10,983 al final | Idem | Pág. 10 | Verificado (repetición) | `results/stress.json` | Idem |
| C25 | Centro simple frente a barrido izquierdo (ref. 4): media 6,015 → 4,105 (−31,75 %), Pr(D ≥ 8) 45,70 % → 13,38 %, 4 251 tokens; la ruta empata | Cursor uniforme en la sangría | Pág. 11 | Verificado; **ampliado** | Repetición exacta. Nuevo: con esas anchuras (4, 8, 12, 16, 20) el centro es óptimo entre **todas** las segmentaciones con igual número de tokens (E1, `results/new/adversarial`) | Cinco anchuras, dos archivos |
| C26 | La ventaja del centro depende de dónde escribe el cursor | — | Pág. 10 (recuadro) | Medido (exploratorio) | E1 con el cursor al final de la racha: el barrido izquierdo tiene D = 0 y el centro 3,778 (b = 4). Con el cursor en los bordes el centro sigue ganando (4,391 frente a 5,346) | Leyes sintéticas de cursor |
| C27 | El GP no supera al azar con 16 consultas | 256 planes precalculados, 64 semillas | Pág. 12 | **Negativo** reproducido y reforzado | Repetición exacta. Además, el barrido de inversiones de un bit encuentra el óptimo en su 2.ª consulta en 64/64 semillas | Solo 16 valores distintos de J |

## Colas de BPE (suplemento)

| ID | Afirmación | Hipótesis | Fuente | Estado | Prueba o contraejemplo | Alcance |
|---|---|---|---|---|---|---|
| C28 | S(n) = (n + 1)/2ⁿ y 3/2^{n+1}; cociente 2(n + 1)/3; 22 a 32 bytes | Fuente binaria uniforme, letra a antepuesta | Pág. 13 | Verificado | Exacto hasta n = 128 (prototipo) | Dos órdenes |
| C29 | El autómata calcula la cola exacta; retraso ≤ B | Pasadas por regla, izquierda a derecha | Pág. 14 | Verificado | 512 + 6 valores (prototipo); recurrencias mínimas exactas verificadas en 160 casos | Diccionarios pequeños |
| C30 | lím S(n)^{1/n} = máx λ(t) sobre autopares efectivos | Markov estacionaria positiva; letra antepuesta con soporte completo | Pág. 15 | **Conjetura** | Coincide en 80/80 diccionarios pequeños (Berlekamp–Massey sobre Q). Con letra fija falla en 25/160 casos por ciclos inaccesibles, como advierte la pág. 15. Sin demostración | 80 diccionarios binarios |
| C31 | Términos polinómicos cuando varias fases tienen la misma tasa | — | Pág. 14 | Verificado (observación) | Polo doble en 10 diccionarios, todos con dos autopares de tasa máxima; dos autopares no bastan (34 casos con polo simple). Raíces distintas de igual módulo (±r) en el caso anidado `ab ĀĀ bb` | Idem |
| C32 | Criterio de radio infinito (autopar efectivo) | Condición de orden | Pág. 15 / [1] | Previo (no nuevo) | Teorema 12 de Nidhögg (2026); no se presenta como propio | — |

## Prioridad

| ID | Afirmación | Estado | Detalle |
|---|---|---|---|
| C33 | Novedad de C1–C18 | No establecida | Ver `docs/bibliography.md`. No hallamos enunciados previos de la frontera cuantitativa, pero el fenómeno (las regiones periódicas no admiten anclaje local) es conocido. No se afirma prioridad. |

## Ensayo confirmatorio (protocolo congelado en `e2c7d83`, código en `9c166b1`, ejecución única)

Corpus: 242 proyectos (134 Python, 108 Rust) en 109 familias; confirmación con 120 proyectos de 56 familias, 119 con sangría por espacios y 1,87 M líneas con sangría. Edición primaria: un espacio en un hueco uniforme de la sangría inicial (anchuras 1–32). Cifras en `results/confirmatory/summary.md`.

| ID | Afirmación | Hipótesis | Fuente | Estado | Prueba o contraejemplo | Alcance |
|---|---|---|---|---|---|---|
| C34 | H1: la ruta no reduce materialmente la pérdida frente al centro simple a igual número de tokens (b = 8) | Margen ±0,25 bytes, TOST | Pág. 18; protocolo §1 | Medido (confirmatorio): **equivalencia** | −0,166 bytes por edición, IC 90 % [−0,183; −0,150]; 106 proyectos necesarios, 119 disponibles. Decisión pre-registrada: el centro simple es el resultado constructivo | Python y Rust, cursor uniforme |
| C35 | La diferencia de H1 no es nula | — | — | Medido | p < 10⁻³⁰ (unilateral); 2,9 % de la pérdida del centro (5,502 frente a 5,668); la ruta alcanza el oráculo por transición best8. Por debajo del umbral material fijado | Idem |
| C36 | S1: el centro simple reduce la pérdida frente al barrido izquierdo (b = 4) | Igual número de tokens | Págs. 11 y 18 | Medido (confirmatorio): **sí** | −26,2 % (IC 95 % 25,3–27,0); Python 28,1 %, Rust 23,6 %. El piloto daba 31,75 % | Idem |
| C37 | Con b = 4 el centro es casi óptimo entre todas las segmentaciones con igual número de tokens | — | Nuevo | Medido | 3,929 frente a 3,921 del oráculo | Idem |
| C38 | La ley del cursor invierte la clasificación | — | Pág. 10 | Medido (descriptivo) | Al final de la sangría: barrido izquierdo 0,01, ruta8 6,62; al inicio: ruta8 1,52, barrido izquierdo 8,13 | Leyes sintéticas |
| C39 | Aislar la sangría cuesta tokens y reduce D; un vocabulario mayor comprime más y pierde más | — | Pág. 17 D | Medido (descriptivo) | BPE de línea completa: 7,87 bytes a 0,510 tokens/byte; aislada + centro4: 3,93 a 0,537; BPE de 1024 fusiones: 9,23 a 0,389 | Idem |
| C40 | Las rachas no son escasas en código | — | Pág. 18 | Medido (descriptivo) | 18,8 % de los bytes; 28,7 % de las ediciones situadas uniformemente; 64,5 % de la pérdida con BPE de línea completa | Python y Rust |
| C41 | Tabulación blanda alineada sin pérdida con tokens ≤ 4 espacios | Lema 1′ | Nuevo | Teorema + Medido | 0 bytes para left4, centre4, route4 y un token por espacio; 5,4–5,8 con b = 8; 8,7 con BPE de línea completa | Anchuras múltiplo de 4 hasta 28 |
| C42 | A igual número de evaluaciones el GP no supera a una heurística simple | 16 evaluaciones, 64 semillas | Pág. 12 | **Negativo** (confirmado) | Arrepentimiento en confirmación: barrido de un bit 0, azar 0,00056, GP 0,00138; el barrido encuentra el óptimo de dev en 3 evaluaciones | Orientación de 8 autopares |
| C43 | El índice incremental reproduce IDs y offsets de la reconstrucción completa | — | Pág. 17 A | Verificado | 24 000 ediciones, 0 discrepancias | 20 archivos de confirmación |
| C44 | Coste de ingeniería | Python 3.12, misma implementación | Pág. 17 E | Medido | Mediana por edición: 70 µs (Fenwick), 216 µs (reescritura), 6,7 ms (completo); p99 124 µs / 1,1 ms / 45 ms; el aislamiento no ralentiza (44 µs) | Idem |
| C45 | Las actualizaciones dispersas no aportan con estas políticas | — | Pág. 17 | Medido | Los tokens perdidos forman siempre un único fragmento contiguo; ventana = D | Idem |
| C46 | Extensión a modelos de lenguaje | — | Pág. 18 | No realizada | Requiere entrenar modelos desde cero; fuera del alcance del entorno | — |
