# 1. Introducción a cProfile

## ¿Qué es cProfile?

`cProfile` es un **perfilador de rendimiento (profiler)** incluido en la biblioteca estándar de Python. Su trabajo es medir, mientras tu programa se ejecuta, **cuánto tiempo pasa dentro de cada función** y **cuántas veces se llama cada una**.

A diferencia de simplemente "adivinar" qué parte del código es lenta, o poner `time.time()` a mano en distintos puntos, cProfile te da una foto completa y automática de todo el árbol de llamadas de tu programa.

## ¿Por qué existe (y qué relación tiene con `profile`)?

Python trae dos perfiladores en la biblioteca estándar:

- **`profile`**: implementado 100% en Python puro. Es más fácil de extender, pero agrega mucho overhead (hace el programa mucho más lento mientras se mide).
- **`cProfile`**: implementado en C como una extensión. Tiene overhead mucho menor y es el que se recomienda para la gran mayoría de los casos.

Ambos módulos exponen básicamente la misma interfaz, así que en la práctica casi siempre vas a usar `cProfile`.

## ¿Cómo funciona internamente?

cProfile es un **perfilador determinístico** (no estadístico). Esto significa que:

- Se engancha (hook) a cada llamada y retorno de función usando el mecanismo de trazado de CPython (`sys.setprofile`).
- Registra el tiempo exacto de entrada y salida de cada función.
- No "samplea" cada cierto intervalo (como sí hacen herramientas como `py-spy`), sino que **captura todas las llamadas**, por lo que el resultado es exacto en cuanto a conteo de llamadas.

La contrapartida es que este enganche a cada llamada agrega overhead, especialmente en código con muchísimas llamadas a funciones pequeñas (por ejemplo, recursión profunda o loops que llaman funciones millones de veces).

## ¿Cuándo conviene usar cProfile?

Usalo cuando:

- Sospechás que tu programa es lento pero no sabés **dónde**.
- Querés saber cuántas veces se llama una función (por ejemplo, para detectar llamadas redundantes o falta de memoización/caché).
- Necesitás datos exactos y reproducibles, no solo una aproximación.
- Estás optimizando código de **CPU-bound** (cálculo intensivo), no de I/O.

No es la herramienta ideal cuando:

- Necesitás perfilar línea por línea dentro de una función (para eso existe `line_profiler`).
- Necesitás medir uso de memoria (para eso existe `memory_profiler` o `tracemalloc`).
- Querés perfilar un proceso en producción sin agregar overhead (para eso conviene un perfilador por muestreo como `py-spy`).
- El cuello de botella es I/O (llamadas de red, disco) — ahí el tiempo "de espera" puede no reflejar bien el problema real; conviene usar herramientas de trazado asíncrono o async profilers.

## Requisitos

Ninguno. `cProfile` es parte de la biblioteca estándar desde Python 2.5, así que no hace falta instalar nada:

```python
import cProfile
```

Para visualización vas a necesitar herramientas externas opcionales, que se explican en `05-visualizacion.md`.

## Siguiente paso

Continuá con **[02-uso-basico.md](02-uso-basico.md)** para ver cómo perfilar tu primer script.
