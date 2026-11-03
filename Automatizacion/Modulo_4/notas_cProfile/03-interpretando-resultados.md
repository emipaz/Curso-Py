# 3. Interpretando los resultados

Entender la salida de cProfile es clave para sacarle provecho. Vamos columna por columna.

## 3.1. Las columnas

Salida típica:

```
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        3    1.339    0.446    1.339    0.446 ejemplo.py:4(tarea_lenta)
```

| Columna     | Significado                                                                                   |
|-------------|------------------------------------------------------------------------------------------------|
| `ncalls`    | Número de llamadas a la función. Si aparecen dos números separados por `/` (ej. `100/20`), el primero es el total de llamadas y el segundo las llamadas "primitivas" (no recursivas). |
| `tottime`   | Tiempo **total** pasado dentro de la función, **excluyendo** el tiempo de sub-llamadas a otras funciones. Es el tiempo "propio". |
| `percall` (1ra) | `tottime` dividido por `ncalls`. Tiempo propio promedio por llamada. |
| `cumtime`   | Tiempo **acumulado** dentro de la función, **incluyendo** el tiempo de todas las sub-llamadas. Para funciones recursivas, este valor es correcto (no se cuenta más de una vez). |
| `percall` (2da) | `cumtime` dividido por las llamadas primitivas. Tiempo acumulado promedio por llamada. |
| `filename:lineno(function)` | Ubicación de la función: archivo, número de línea, y nombre. |

## 3.2. ¿tottime o cumtime? ¿Cuál mirar primero?

- **`tottime` alto** → la función en sí misma es lenta (por ejemplo, tiene un loop pesado, hace cálculos costosos). Es un buen candidato para optimizar directamente.
- **`cumtime` alto pero `tottime` bajo** → la función en sí es rápida, pero llama a otras funciones que son lentas. El problema está "más abajo" en el árbol de llamadas.

Una estrategia típica:

1. Ordená por `cumtime` para ver qué "ramas" del programa consumen más tiempo en general.
2. Una vez identificada la rama, ordená por `tottime` para encontrar la función específica que es realmente lenta (no solo la que agrupa el tiempo de otras).

## 3.3. Filtrando y limitando resultados con pstats

Cuando el programa tiene muchas funciones, la salida completa es difícil de leer. El módulo `pstats` permite filtrar:

```python
import pstats

stats = pstats.Stats('resultado.prof')
stats.sort_stats('tottime')

# Mostrar solo las 10 funciones más costosas
stats.print_stats(10)

# Mostrar solo funciones cuyo nombre contenga "procesar"
stats.print_stats('procesar')

# Combinar: top 10 que además coincidan con un patrón
stats.print_stats('procesar', 10)

# Filtrar por fracción (ej: mostrar el 20% superior)
stats.print_stats(0.2)
```

## 3.4. Ver quién llama a quién

Además de la tabla plana, `pstats` permite ver las relaciones de llamada:

```python
# Qué funciones llaman a "tarea_lenta"
stats.print_callers('tarea_lenta')

# Qué funciones son llamadas por "procesar_lista"
stats.print_callees('procesar_lista')
```

Esto es muy útil para funciones utilitarias que se llaman desde muchos lugares distintos (por ejemplo, una función de logging o de acceso a base de datos): te permite ver **desde dónde** viene la mayor parte de las llamadas costosas.

## 3.5. Un ejemplo completo de análisis

```python
import pstats

stats = pstats.Stats('resultado.prof')
stats.strip_dirs()          # quita rutas absolutas largas, más legible
stats.sort_stats('cumulative')
stats.print_stats(15)

print("\n--- ¿Quién llama a tarea_lenta? ---")
stats.print_callers('tarea_lenta')
```

`strip_dirs()` es muy recomendable: sin eso, cada función aparece con la ruta absoluta completa del archivo, lo cual hace la tabla mucho más difícil de leer.

## 3.6. Casos particulares en la lectura

- **Funciones built-in** (como `{built-in method time.sleep}` o `{built-in method builtins.exec}`): cProfile también las perfila, aunque no tengan número de línea de tu código. Un `tottime` alto en `time.sleep` normalmente significa que ese tiempo es "de espera", no de CPU — no tiene sentido "optimizarlo" salvo reduciendo la necesidad de esperar.
- **Funciones recursivas**: `ncalls` muestra `total/primitivas`. Por ejemplo `1000/1` en una función recursiva de fibonacci significa que hubo 1000 llamadas totales pero solo 1 "llamada raíz" no recursiva.
- **Overhead del propio profiler**: vas a ver algo de tiempo atribuido a objetos internos como `_lsprof.Profiler`. Es esperable y normalmente insignificante frente al resto.

## Siguiente paso

Para trabajar con múltiples corridas, comparar resultados y opciones más avanzadas de `pstats`, seguí con **[04-uso-avanzado.md](04-uso-avanzado.md)**.
