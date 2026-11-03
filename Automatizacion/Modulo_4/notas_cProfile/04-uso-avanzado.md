# 4. Uso avanzado

## 4.1. Combinar múltiples archivos de resultados

Si perfilaste varias corridas por separado (por ejemplo, distintos escenarios de prueba) y las guardaste en archivos `.prof` distintos, `pstats.Stats` puede combinarlas para ver estadísticas agregadas:

```python
import pstats

stats = pstats.Stats('corrida1.prof')
stats.add('corrida2.prof')
stats.add('corrida3.prof')

stats.sort_stats('cumulative')
stats.print_stats(10)
```

Esto es útil, por ejemplo, si perfilás cada request de un servidor por separado y después querés ver el comportamiento agregado.

## 4.2. Comparar el rendimiento antes/después de una optimización

Una forma simple de comparar dos versiones de tu código:

```python
import cProfile
import pstats
import io

def perfilar_a_string(func, *args, **kwargs):
    profiler = cProfile.Profile()
    profiler.enable()
    func(*args, **kwargs)
    profiler.disable()

    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).sort_stats('cumulative').print_stats(5)
    return stream.getvalue()

print("=== ANTES ===")
print(perfilar_a_string(version_antigua, datos))

print("=== DESPUÉS ===")
print(perfilar_a_string(version_nueva, datos))
```

Para comparaciones más precisas y menos ruidosas, conviene correr cada versión varias veces y promediar, ya que el tiempo de reloj puede variar entre corridas por factores externos (otros procesos, garbage collector, etc.).

## 4.3. Perfilar solo una porción del programa (perfilado parcial)

A veces querés perfilar solo una sección específica dentro de una ejecución larga, sin afectar el resto con el overhead del profiler:

```python
import cProfile

profiler = cProfile.Profile()

# ... código que NO querés perfilar ...

profiler.enable()
seccion_critica()
profiler.disable()

# ... más código que NO querés perfilar ...

profiler.print_stats(sort='cumulative')
```

Podés incluso pausar y reanudar varias veces con el mismo objeto `Profile`, acumulando estadísticas de distintos tramos:

```python
profiler.enable()
parte_1()
profiler.disable()

# código sin perfilar

profiler.enable()
parte_2()
profiler.disable()

profiler.print_stats(sort='tottime')
```

## 4.4. Perfilar procesos con multiprocessing

Un `cProfile.Profile()` normal **no** perfila automáticamente los procesos hijos creados con `multiprocessing`, porque cada proceso tiene su propio intérprete de Python. Hay que envolver la función que corre en el proceso hijo:

```python
import cProfile
import pstats
from multiprocessing import Process

def tarea_en_proceso_hijo(datos, archivo_salida):
    profiler = cProfile.Profile()
    profiler.enable()

    procesar(datos)

    profiler.disable()
    profiler.dump_stats(archivo_salida)

if __name__ == "__main__":
    p = Process(target=tarea_en_proceso_hijo, args=(mis_datos, "proceso_1.prof"))
    p.start()
    p.join()

    stats = pstats.Stats("proceso_1.prof")
    stats.sort_stats("cumulative").print_stats(10)
```

Cada proceso debe guardar su propio archivo `.prof` (por ejemplo, incluyendo el PID en el nombre), y después podés combinarlos con `stats.add(...)` como se vio en 4.1.

## 4.5. Perfilar código con threading

Con hilos (`threading`), un solo `cProfile.Profile()` en el hilo principal **no captura automáticamente** lo que pasa en otros hilos, porque cada hilo tiene su propio "profile hook". Para perfilar un hilo específico, hay que instalar el profiler dentro de esa función:

```python
import cProfile
import pstats
import threading

resultados = {}

def hilo_perfilado(nombre, func, *args):
    profiler = cProfile.Profile()
    profiler.enable()
    func(*args)
    profiler.disable()
    resultados[nombre] = profiler

t1 = threading.Thread(target=hilo_perfilado, args=("hilo-1", tarea_lenta))
t1.start()
t1.join()

pstats.Stats(resultados["hilo-1"]).sort_stats("cumulative").print_stats(10)
```

**Nota:** cProfile no es la herramienta más precisa para diagnosticar problemas de concurrencia (contención de locks, tiempos de espera entre hilos). Para eso son más apropiadas herramientas especializadas como `py-spy` (que puede samplear todos los hilos de un proceso vivo) o el módulo `threading` con timers manuales.

## 4.6. Perfilar código async (asyncio)

cProfile perfila funciones síncronas normalmente, pero con `asyncio` el tiempo "de espera" dentro de un `await` (por ejemplo, esperando una respuesta de red) puede aparecer como tiempo dentro del event loop, no de tu función. Para perfilar una corrutina específica:

```python
import asyncio
import cProfile
import pstats

async def tarea_async():
    await hacer_algo()

def perfilar_async(coro):
    profiler = cProfile.Profile()
    profiler.enable()
    asyncio.run(coro)
    profiler.disable()
    pstats.Stats(profiler).sort_stats('cumulative').print_stats(10)

perfilar_async(tarea_async())
```

Ten en cuenta que esto perfila **todo el event loop** mientras corre esa corrutina, incluyendo el tiempo de espera de I/O, que no es "tiempo de CPU real" sino tiempo bloqueado esperando. Para I/O-bound async, suele ser más útil medir latencias con herramientas de tracing (como `opentelemetry`) que con cProfile.

## 4.7. Exportar y compartir resultados: `pstats.Stats` a texto

Si necesitás compartir un reporte de texto plano (por ejemplo, para pegar en un ticket o PR), podés redirigir la salida a un archivo:

```python
import pstats

with open("reporte.txt", "w") as f:
    stats = pstats.Stats("resultado.prof", stream=f)
    stats.strip_dirs()
    stats.sort_stats("cumulative")
    stats.print_stats()
```

## 4.8. Atributos útiles del objeto Profile

Además de `enable()`, `disable()`, `print_stats()` y `dump_stats()`, el objeto `cProfile.Profile` acepta algunos parámetros al crearse:

```python
profiler = cProfile.Profile(
    timer=None,       # función de tiempo personalizada (por defecto usa el reloj del sistema)
    timeunit=0.0,      # unidad de tiempo si se usa un timer personalizado
    subcalls=True,     # si se deben registrar sub-llamadas (default True)
    builtins=True,      # si se deben perfilar funciones built-in (default True)
)
```

Usar un `timer` personalizado es útil en casos avanzados donde el reloj del sistema no es suficientemente preciso o querés medir otra unidad (por ejemplo, ciclos de CPU en vez de tiempo real).

## Siguiente paso

Para ver los resultados de forma gráfica en vez de tablas de texto, seguí con **[05-visualizacion.md](05-visualizacion.md)**.

