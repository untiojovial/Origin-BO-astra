# Bibliografía verificada y búsqueda de prioridad

Fecha de las búsquedas: 26 dic 2026 (UTC). Herramienta: buscador web del entorno (modo estándar o extendido) y lectura directa de las páginas de arXiv, ACL Anthology, PMLR, DBLP y Dagstuhl. Para [1], [8] y [9] se leyó el texto (HTML de arXiv); las partes no leídas literalmente se indican. «Verificado» significa que título, autores, versión y sede coinciden con una fuente primaria; no significa que se hayan comprobado todas sus demostraciones.

## Referencias de la página 19

| # | Referencia verificada | Versión / sede | Qué cubre y qué no |
|---|---|---|---|
| 1 | N. Nidhögg. *The Left Ripple of Byte-Pair Encoding: Certified Lookbehind for Every Dictionary*. arXiv:2611.13061 | v1, 9 nov 2026; preprint, sin sede; 87 págs. | Define el «origin ripple» ρ(a, x) para anteponer una letra y la «label distance» (distancia de edición entre secuencias de tokens, Prop. 1: λ ≤ ρ + 1). Lema 11 (reinicio): ρ es la primera frontera común. Teorema 12 (según la introducción; enunciado formal no leído literalmente): bajo la condición de orden el radio es infinito exactamente cuando alguna regla (t, t) es efectiva. Censo de 484 diccionarios. **No** contiene análisis probabilístico (colas, funciones generatrices, tasas), ni inserciones dentro de rachas, cursor o editores. Es el antecedente más próximo de las páginas 13–15 y la fuente de los criterios deterministas, que no presentamos como nuevos. |
| 2 | M. Berglund, B. van der Merwe. *Formalizing BPE Tokenization*. EPTCS 388 (NCMA 2023), 16–27 | 2023 | Variantes SentencePiece y HuggingFace de BPE; tokenización en línea. Fija supuestos de orden. |
| 3 | M. Berglund, W. Martens, B. van der Merwe. *Constructing a BPE Tokenization DFA*. arXiv:2405.07671 (CIAA 2024) | v1 may 2024, v2 may 2025 | Autómatas sobre tokenizaciones BPE; transductor subsecuencial. Reconocedor de secuencias válidas, no el proceso ponderado de dos ejecuciones de la pág. 14. |
| 4 | V. Zouhar, C. Meister, J. Gastaldi, L. Du, T. Vieira, M. Sachan, R. Cotterell. *A Formal Perspective on Byte-Pair Encoding*. Findings of ACL 2023, 598–614 | arXiv:2306.16837 v3 sep 2024 | BPE como optimización combinatoria (aproximación submodular), algoritmo O(N log M). Objetivo de compresión, no de procedencia. |
| 5 | S. Jiang, R. Gong. *Incremental BPE Tokenization*. ICML 2026, PMLR 306: 52312–52342 | arXiv:2605.30813 | Mantiene la tokenización BPE de todos los prefijos en O(log² t) por byte. Complejidad de procesar un prefijo nuevo: otra cantidad, no la pérdida de procedencia. |
| 6 | J. Ellert, T. Kociumaka. *Time-Optimal Construction of String Synchronizing Sets*. STACS 2026, LIPIcs 364, 36:1–36:22 | arXiv:2602.11324 | Construcción óptima de conjuntos sincronizantes. Los conjuntos sincronizantes (Kempa y Kociumaka 2019) excluyen explícitamente las regiones periódicas, que es justo donde vive nuestro lema. |
| 7 | D. Krieger, N. Rampersad, J. Shallit. *Finding the growth rate of a regular language in polynomial time*. arXiv:0711.4990; versión ampliada con P. Gawrychowski en DLT 2008 e IJFCS 21(4), 2010 | 2007–2010 | Crecimiento polinómico frente a exponencial de lenguajes regulares. La ponderación por una fuente requiere pasos adicionales (pág. 19). |
| 8 | B. Lester, J. Lee, A. Alemi, J. Pennington, A. Roberts, J. Sohl-Dickstein, N. Constant. *Training LLMs over Neurally Compressed Text*. arXiv:2404.03626 | v3 12 dic 2024; aceptado en TMLR | Sec. 6.1: la tokenización por codificación aritmética es menos estable que SentencePiece ante cambios de prefijo; lo miden con distancia de Levenshtein entre secuencias de tokens (texto de la sección leído solo como resumen). Es precisamente la métrica que no usamos como sustituto de D. |
| 9 | N. Nidhögg. *Certified Splitting: Decidability and Anchor Supply for Maximal-Munch Tokenization*. arXiv:2610.08854 | v1 4 oct 2026, v2 1 nov 2026; preprint | Solo máxima coincidencia (no BPE con rangos). Anclas certificadas; Prop. 1: con T = {aa}, a^{2n} no tiene anclas. Teorema 5: daño de una sustitución localizado. **No** tiene resultados de inserción ni cotas para rachas largas sin anclas. |

Todas las referencias de la página 19 existen y su descripción en el PDF es correcta en lo esencial. Dos precisiones: [8] mide estabilidad con distancia de edición entre secuencias de tokens, no con procedencia de bytes; [1] usa ya la palabra «origin» para la posición de inicio del token que cubre un byte.

## Referencias añadidas (verificadas)

| Referencia | Por qué |
|---|---|
| D. Kempa, T. Kociumaka. *String Synchronizing Sets: Sublinear-Time BWT Construction and Optimal LCE Data Structure*. STOC 2019. arXiv:1904.04228 | Anclaje local consistente; la periodicidad es la excepción que tratan aparte. |
| G. Cormode, S. Muthukrishnan. *The string edit distance matching problem with moves*. ACM TALG 3(1), 2007 (SODA 2002) | Edit-sensitive parsing: las repeticiones de un símbolo se analizan con una regla alineada a la izquierda, fuera del mecanismo de marcas. |
| S. C. Sahinalp, U. Vishkin. *Efficient approximate and dynamic matching of patterns using a labeling paradigm*. FOCS 1996, 320–328 | Origen del análisis localmente consistente. |
| A. Muthitacharoen, B. Chen, D. Mazières. *A Low-Bandwidth Network File System*. SOSP 2001, 174–187 | Segmentación definida por contenido para resistir inserciones; el desplazamiento de fronteras es el mismo fenómeno en deduplicación. |
| A. van Deursen, P. Klint, F. Tip. *Origin tracking*. J. Symbolic Computation 15(5–6): 523–545, 1993 | Antecedente del término «origen» para relaciones de procedencia en transformaciones. |
| A. Gersho, R. M. Gray. *Vector Quantization and Signal Compression*. Kluwer, 1992 | Cuantización escalar óptima de una variable uniforme: el valor 1/(4M) de la pág. 7 tras la reducción. |
| Y. Emek, P. Fraigniaud, A. Korman, A. Rosén. *Online computation with advice*. TCS 412(24): 2642–2656, 2011 (ICALP 2009) | Modelo de bits de consejo por petición. |
| B. Haeupler. *Optimal document exchange and new codes for insertions and deletions*. FOCS 2019, 334–347 | Intercambio de documentos: información necesaria para sincronizar tras ediciones. |
| T. A. Wagner, S. L. Graham. *Efficient and flexible incremental parsing*. ACM TOPLAS 20(2), 1998 | Reanálisis incremental en editores; contexto de la fase A. |
| P. M. Fenwick. *A new data structure for cumulative frequency tables*. Software: Practice and Experience 24(3): 327–336, 1994 | Offsets diferidos en el índice incremental. |
| R. Sennrich, B. Haddow, A. Birch. *Neural Machine Translation of Rare Words with Subword Units*. ACL 2016, 1715–1725 | BPE para subpalabras. |
| I. Provilkov, D. Emelianenko, E. Voita. *BPE-Dropout*. ACL 2020, 1882–1892 | Segmentación no determinista: fuera del alcance del lema, que exige determinismo. |
| B. Phan, M. Havasi, M. Muckley, K. Ullrich. *Understanding and Mitigating Tokenization Bias in Language Models*. arXiv:2406.16829 (ICML 2024 workshop) | Efectos de la tokenización sobre el modelo: separa segmentación de calidad del modelo. |
| M. Cognetta, N. Okazaki. *Tokenization as Finite-State Transduction*. Computational Linguistics 51(4), 2025. arXiv:2410.15696 | BPE como transductor finito. |
| K. Mamouras, A. W. Li, Y. Yang. *An Efficient Algorithm for Streaming BPE Tokenization*. PACMPL 10 (PLDI 2026): 2085–2108 | Cota de retardo de un conjunto de reglas BPE; relacionado con el retardo B de la pág. 14. |

Gage (1994), *A New Algorithm for Data Compression*, se cita a través de Sennrich et al.; no encontramos una fuente primaria en línea con volumen y páginas, así que no se cita en el manuscrito.

## Búsqueda adversarial de prioridad

| Afirmación | Búsquedas (cadena) | Resultado más próximo | Conclusión |
|---|---|---|---|
| Lema de incompatibilidad y frontera (págs. 4–6) | "tokenization stability under edits insertion runs of identical characters lower bound deterministic segmentation" (extendida); "locally consistent parsing periodic runs …"; "content-defined chunking long runs of identical bytes boundary shift" | Folklore: las regiones periódicas no admiten anclaje local (conjuntos sincronizantes, ESP, CDC). [9] Prop. 1: a^{2n} sin anclas para {aa}. [1]: radio infinito con autopares efectivos | No hallamos un enunciado previo de la cota cuantitativa (media, cuantiles, colas) ni de la frontera conjunta con la compresión. El lema es elemental; lo presentamos como forma cuantitativa de un fenómeno conocido, no como descubrimiento del fenómeno. La ausencia de coincidencias no acredita prioridad. |
| Información del cursor (pág. 7) | "advice complexity", "online computation with advice", cuantización escalar | Gersho y Gray: error absoluto medio de la cuantización uniforme | El valor 1/(4M) es clásico; solo la reducción es propia. |
| Colas BPE (págs. 13–15) | títulos de [1], [3], [5]; "Online Tokenization with Optimal Delay"; streaming BPE | [1] caracteriza el radio infinito sin probabilidades; Mamouras et al. acotan el retardo | La tasa probabilística sigue siendo conjetura; los criterios deterministas son de [1]. |
| Política con estado O(b) | "incremental BPE", "incremental parsing" | [5], Wagner y Graham | Los algoritmos incrementales previos mantienen la tokenización canónica; la comparación de procedencia con y sin estado no apareció. Se presenta como observación sencilla. |

Bases consultadas a través del buscador: arXiv, ACL Anthology, PMLR, DBLP, Dagstuhl (LIPIcs), ACM DL (metadatos), sitios de autores. No se consultaron bases de pago.
