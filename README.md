# ORIGIN · Prototipo de investigación

El documento científico está dentro del ZIP. Para Claude Code, comienza por [START_HERE.md](START_HERE.md).

## Comprobación local

```bash
python -B src/verify.py
```

Utiliza la biblioteca estándar. Repite los casos matemáticos, contrasta dos codificadores en el caso binario, revisa las tablas guardadas y compara el programa dinámico con la enumeración en un menú pequeño. La parte de archivo revisa agregados guardados y no equivale a repetir el ensayo de GP desde sus fuentes.

## Reproducción completa con las fuentes públicas

Usa un entorno virtual con Python 3.12.16 y un directorio de trabajo de confianza. Si ya cuentas con el commit indicado, pasa su carpeta `axisforge_bo` al último comando. En otro caso puedes crear una copia local separada del repositorio. Estos comandos son de lectura para el remoto.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
git clone --filter=blob:none --no-checkout https://github.com/untiojovial/AXISFORGE3D.git ../origin-ax-reference
git -C ../origin-ax-reference checkout --detach 80013bcb260dbbb6e6b620f115a441e8cc020015
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
python -B src/verify.py ../origin-ax-reference/axisforge_bo
```

El verificador contrasta los nueve identificadores de objeto Git tras normalizar CRLF. Trabaja en un directorio temporal e importa localmente el código de `models.py` y `acquisitions.py` del commit de referencia. No ejecuta llamadas de red. Los módulos de terceros no se redistribuyen en este paquete. Debe terminar en `Full replay matches the six result files.` Si cambia la plataforma, investiga cualquier diferencia, en especial empates de adquisición y redondeo de BLAS. No alteres las tablas de referencia para forzar una coincidencia.

## Archivos de resultados

- `source.json` identifica el commit, la ruta y los nueve objetos de Git. Las versiones normalizadas se registran en `manifest.json`.
- `development.json` almacena 256 planes L/R en orden lexicográfico. Sus índices de base cero son los índices usados por `search.json`. En el entero del codificador, el bit i identifica la regla de rango i. No confundas esos bits con el índice de una fila.
- `audit.json` recoge el ensayo de borde sobre 202 líneas, con una inserción al comienzo y una duplicación del byte final. En la columna final no se duplica necesariamente un espacio.
- `stress.json` muestra la prueba condicionada a las 180 líneas con sangría. Las claves L/R ordenan los ocho autopares por rango como en la tabla de desarrollo. RLLLLLLL solo invierte la fusión de dos espacios. RRRRLLLL invierte las cuatro fusiones de espacios, de rangos 0, 1, 2 y 41.
- `bridge.json` contiene métricas y planes por longitud. Los nombres `fixed` expresan igualdad de número de tokens frente a la izquierda, no necesariamente igualdad de tamaño máximo de cada bloque. El centro simple usa los mismos tamaños que el plan izquierdo y cambia la colocación.
- `search.json` contiene las trazas de los dos métodos con 64 semillas y el barrido de inversiones de un bit. El GP no fue superior en el ensayo de 16 consultas.

## Alcance

Los nueve archivos son materiales de desarrollo. Las ediciones son sintéticas y no representan el comportamiento observado de usuarios. La pérdida se refiere a offsets de bytes, no a equivalencia semántica, rendimiento lingüístico, caché de atención ni tiempo de inferencia. Las herramientas de enumeración usan tamaños pequeños. El autómata detiene la construcción al alcanzar su límite. No se afirma una cota práctica para vocabularios industriales.
