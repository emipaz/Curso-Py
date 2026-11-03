# 7. Ejemplos prácticos

## 7.1. Optimizar un loop con búsquedas repetidas

**Problema:** código que busca elementos en una lista dentro de un loop, algo notoriamente lento por ser O(n) en cada búsqueda.

```python
# version_lenta.py
import cProfile
import pstats

def buscar_duplicados_lento(lista):
    duplicados = []
    vistos = []
    for item in lista:
        if item in vistos:          # búsqueda O(n) en una lista
            duplicados.append(item)
        else:
            vistos.append(item)
    return duplicados

if __name__ == "__main__":
    datos = list(range(5000)) * 2
    with cProfile.Profile() as profiler:
        buscar_duplicados_lento(datos)
    pstats.Stats(profiler).sort_stats('tottime').print_stats(5)
```

Al perfilar esto, vas a ver que `tottime` está casi todo concentrado en `buscar_duplicados_lento`, con un `ncalls` bajo (solo se llama una vez) pero un tiempo alto — indicio de que el problema es la **complejidad algorítmica interna**, no la cantidad de llamadas a otras funciones.

**Solución:** cambiar la lista `vistos` por un `set`, que tiene búsqueda O(1):

```python
def buscar_duplicados_rapido(lista):
    duplicados = []
    vistos = set()
    for item in lista:
        if item in vistos:
            duplicados.append(item)
        else:
            vistos.add(item)
    return duplicados
```

Al volver a perfilar, el tiempo baja drásticamente — este es el flujo típico: **medir → identificar → optimizar → volver a medir**.

## 7.2. Detectar llamadas redundantes (falta de caché)

```python
import cProfile
import pstats

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

with cProfile.Profile() as profiler:
    fibonacci(28)

stats = pstats.Stats(profiler).sort_stats('ncalls')
stats.print_stats(5)
```

Acá `ncalls` va a mostrar un número enorme de llamadas (cientos de miles) para calcular un solo valor de fibonacci — una señal clara de que falta memoización.

**Solución:**

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
```

Perfilando de nuevo, `ncalls` baja de cientos de miles a menos de 30 llamadas.

## 7.3. Perfilar un endpoint de una API (Flask)

Es común querer perfilar solo una ruta específica de una API, no toda la app. Se puede usar un middleware simple:

```python
from flask import Flask, request
import cProfile
import pstats
import io

app = Flask(__name__)

class ProfilerMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        profiler = cProfile.Profile()
        profiler.enable()

        def custom_start_response(status, headers, exc_info=None):
            profiler.disable()
            stream = io.StringIO()
            pstats.Stats(profiler, stream=stream).sort_stats('cumulative').print_stats(15)
            print(stream.getvalue())
            return start_response(status, headers, exc_info)

        return self.app(environ, custom_start_response)

app.wsgi_app = ProfilerMiddleware(app.wsgi_app)

@app.route("/procesar")
def procesar():
    # lógica del endpoint
    return {"status": "ok"}
```

Cada request a `/procesar` va a imprimir en consola el reporte de perfilado de esa petición específica. Para producción, en vez de un middleware casero como este, se suele usar `werkzeug.middleware.profiler.ProfilerMiddleware` (que ya viene con Werkzeug/Flask) o una herramienta externa como `py-spy` para no afectar el rendimiento real.

```python
from werkzeug.middleware.profiler import ProfilerMiddleware

app.wsgi_app = ProfilerMiddleware(
    app.wsgi_app,
    restrictions=[15],          # top 15 funciones
    profile_dir="./perfiles"    # guarda un .prof por cada request
)
```

## 7.4. Perfilar una consulta a base de datos vs. el procesamiento en Python

Un patrón muy común es descubrir que el "cuello de botella" no está en tu código Python sino en la librería del driver de base de datos (por ejemplo, `psycopg2` o el ORM). cProfile lo muestra igual, porque perfila cualquier función Python que se ejecute, incluidas las de librerías de terceros:

```python
import cProfile
import pstats

def obtener_y_procesar(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tabla_grande")
    filas = cursor.fetchall()
    return [transformar(fila) for fila in filas]

with cProfile.Profile() as profiler:
    obtener_y_procesar(conexion)

stats = pstats.Stats(profiler).sort_stats('cumulative')
stats.print_stats(10)
```

Si en la tabla de resultados ves que `cursor.execute` o `fetchall` concentran la mayor parte del `cumtime`, el problema está en la consulta SQL o en la cantidad de datos traídos (falta de índices, falta de paginación), **no** en el código Python de `transformar()`. Esto evita perder tiempo optimizando la parte equivocada.

## 7.5. Script reutilizable: reporte de perfilado en un solo comando

Para no repetir el mismo boilerplate en cada proyecto, un script auxiliar reutilizable:

```python
# perfilar.py
"""
Uso: python perfilar.py mi_script.py [args...]
Genera resultado.prof y muestra un resumen en consola.
"""
import cProfile
import pstats
import sys
import runpy

def main():
    if len(sys.argv) < 2:
        print("Uso: python perfilar.py <script.py> [args...]")
        sys.exit(1)

    script = sys.argv[1]
    sys.argv = sys.argv[1:]  # el script ve sus propios argv

    profiler = cProfile.Profile()
    profiler.enable()
    runpy.run_path(script, run_name="__main__")
    profiler.disable()

    profiler.dump_stats("resultado.prof")

    stats = pstats.Stats(profiler)
    stats.strip_dirs().sort_stats("cumulative")
    print("\n=== TOP 15 por tiempo acumulado ===")
    stats.print_stats(15)

    stats.sort_stats("tottime")
    print("\n=== TOP 15 por tiempo propio ===")
    stats.print_stats(15)

if __name__ == "__main__":
    main()
```

Uso:

```bash
python perfilar.py mi_script.py --algun-argumento
```

Esto deja `resultado.prof` guardado y además imprime dos vistas útiles en consola, listo para copiar y pegar en un análisis o PR.

## Resumen final

- Medí antes de optimizar: la intuición sobre qué es "lento" suele fallar.
- Distinguí `tottime` (la función en sí) de `cumtime` (la función + todo lo que llama).
- Usá datos representativos del caso real.
- Para casos que cProfile no cubre bien (línea por línea, memoria, producción en vivo), recurrí a `line_profiler`, `memory_profiler`/`tracemalloc` o `py-spy` respectivamente.
- Visualizá con `snakeviz` cuando la tabla de texto se vuelva difícil de leer.
