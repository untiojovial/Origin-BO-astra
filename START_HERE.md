# ORIGIN · Encargo para Claude Code

Lee el PDF incluido en esta carpeta. Trabaja sobre una copia separada y conserva la referencia. El objetivo científico principal está en las páginas 3 a 8. La programación dinámica y los experimentos ponen a prueba esa teoría. El GP es un control. Las funciones generatrices son una extensión para BPE ordenado. El nombre ORIGIN es provisional.

## Primera ejecución

Desde esta carpeta y con Python 3.12 ejecuta el siguiente comando. No necesita instalar dependencias, acceder a GitHub ni tener una GPU.

```bash
python -B src/verify.py
```

El comando debe terminar con `Archived metrics verified.` y `Small dynamic program verified.` después de las enumeraciones. Incluye 43.690 parejas, 15.360 planes de construcción, 73.533 comparaciones de menús de dos y 512 más 6 comprobaciones de colas, además de las dos identidades binarias hasta 128. No desactives las aserciones.

## Tareas por orden

1. Reproduce el piloto disponible antes de modificarlo. Crea un registro de qué comandos se ejecutaron y con qué entorno. Si el directorio de AxisForgeBO no está disponible, trabaja con la vía local, guarda esa limitación y sigue con las pruebas que sí puedes completar.
2. En `docs/claims.md` asigna a cada resultado hipótesis, demostración, refutación, fuente y estado. Comprueba el lema de solapamiento para inserciones en bordes y en el interior de un token. Comprueba en particular la excepción t = 0 y los redondeos. Distingue el caso de información lateral para una transición del de muchas ediciones sucesivas.
3. Revisa la bibliografía de la página 19 y amplíala. Verifica cada título, versión y alcance antes de atribuir prioridad. No presentes los criterios deterministas de Nidhögg como nuevos. Si un argumento se deduce de un trabajo previo, reproduce la deducción y cita la fuente.
4. Implementa un algoritmo independiente para la referencia lenta y añade pruebas aleatorias con semillas fijas. El prototipo usa una partición por longitud. Para el análisis adversarial compara con todos los menús pequeños, la estrategia de centro simple y la segmentación permitida que más conserva bajo una distribución de ediciones.
5. Prepara un ensayo externo siguiendo las páginas 17 y 18. No reutilices estos nueve archivos para decidir un resultado confirmatorio. Incluye un estudio donde todas las variantes usen el mismo número de tokens y otro a igual presupuesto de cómputo. Si cambias la regla canónica, crea otro tokenizador y etiqueta las comparaciones de forma explícita.
6. Implementa las fases independientes que sean viables y entrega manuscrito o nota técnica, fuentes, resultados crudos, entorno y comandos. Distingue predicciones de mediciones. No inventes experimentos, referencias ni garantías. Los resultados negativos son publicables si la pregunta y la evidencia lo justifican.
7. No publiques, envíes, modifiques repositorios remotos ni recopiles datos personales. No cambies la tokenización de un modelo instalado. La aplicación InfinityCode es una posibilidad futura, no un requisito.

## Estructura

- `src/geometry.py` implementa la pérdida por conservación de intervalos. La función `rewards` devuelve pérdidas en orden de huecos aunque su nombre aluda a recompensas.
- `src/advice.py` cubre el menú y la cuantización de una sola transición.
- `src/orders.py` y `src/tails.py` incluyen el codificador y el cálculo racional de colas para reglas a la izquierda. La representación interna de un byte es un carácter Latin-1. Los identificadores nuevos se reservan a partir de 256.
- `src/corpus.py`, `src/measure.py` y `src/stress.py` procesan los nueve archivos, las orientaciones y los huecos de sangría.
- `src/bridge.py` y `src/search.py` cubren la optimización discreta y la repetición con el GP.
- `results/` incluye seis tablas de control y la procedencia. No sobrescribas estas salidas en experimentos posteriores.
- `README.md` explica la repetición completa, la procedencia y las dependencias.

Si se agota el presupuesto del entorno, informa de la última fase realmente ejecutada y deja un comando exacto para continuarla. Mantén separados el proyecto original y los nuevos resultados.
