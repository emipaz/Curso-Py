# Guía completa de cProfile

Esta guía está dividida en varios documentos para facilitar la consulta:

1. **[01-introduccion.md](01-introduccion.md)** — Qué es cProfile, cómo funciona internamente, y cuándo usarlo.
2. **[02-uso-basico.md](02-uso-basico.md)** — Cómo perfilar scripts desde la terminal y dentro del código, con ejemplos.
3. **[03-interpretando-resultados.md](03-interpretando-resultados.md)** — Cómo leer e interpretar la salida, columnas, ordenamiento y filtrado.
4. **[04-uso-avanzado.md](04-uso-avanzado.md)** — pstats a fondo, guardar/cargar resultados, comparar corridas, perfilar código concurrente, decoradores propios.
5. **[05-visualizacion.md](05-visualizacion.md)** — snakeviz, gprof2dot, tuna y otras herramientas para ver los resultados gráficamente.
6. **[06-buenas-practicas.md](06-buenas-practicas.md)** — Errores comunes, overhead, alternativas (line_profiler, memory_profiler, py-spy) y cuándo usar cada una.
7. **[07-ejemplos-practicos.md](07-ejemplos-practicos.md)** — Casos de uso reales: optimizar un loop, una API Flask/FastAPI, una consulta a base de datos, etc.

## Resumen rápido (TL;DR)

```bash
# Perfilar un script completo
python -m cProfile -s cumulative mi_script.py

# Guardar resultados para analizarlos después
python -m cProfile -o salida.prof mi_script.py

# Ver los resultados en el navegador
pip install snakeviz
snakeviz salida.prof
```

```python
# Perfilar una función específica dentro del código
import cProfile
import pstats

with cProfile.Profile() as profiler:
    mi_funcion_costosa()

stats = pstats.Stats(profiler).sort_stats('cumulative')
stats.print_stats(10)
```

Si es tu primera vez, empezá por **01-introduccion.md**.
