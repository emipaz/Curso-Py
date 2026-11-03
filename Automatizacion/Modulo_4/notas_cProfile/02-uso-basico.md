# 2. Uso básico de cProfile

Hay tres formas principales de usar cProfile: **desde la línea de comandos**, **dentro del código con la API programática**, y **dentro de un intérprete interactivo**. Vemos las tres.

## 2.1. Desde la línea de comandos

Esta es la forma más rápida de empezar: no requiere modificar el código en absoluto.

### Script de ejemplo

Supongamos que tenemos este archivo `ejemplo.py`:

```python
# ejemplo.py
import time

def tarea_lenta():
    total = 0
    for i in range(1_000_000):
        total += i ** 2
    return total

def tarea_con_sleep():
    time.sleep(0.5)

def procesar_lista(n):
    return [tarea_lenta() for _ in range(n)]

def main():
    procesar_lista(3)
    tarea_con_sleep()

if __name__ == "__main__":
    main()
```

### Perfilarlo

```bash
python -m cProfile ejemplo.py
```

Salida (resumida):

```
         3000009 function calls in 1.842 seconds

   Ordered by: standard name

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    1.842    1.842 ejemplo.py:1(<module>)
        1    0.501    0.501    0.501    0.501 ejemplo.py:10(tarea_con_sleep)
        3    1.339    0.446    1.339    0.446 ejemplo.py:4(tarea_lenta)
        1    0.000    0.000    1.339    1.339 ejemplo.py:13(procesar_lista)
        1    0.000    0.000    1.842    1.842 ejemplo.py:16(main)
        1    0.000    0.000    1.842    1.842 {built-in method builtins.exec}
        1    0.501    0.501    0.501    0.501 {built-in method time.sleep}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### Ordenando los resultados

Por defecto el orden no es muy útil. Con `-s` (sort) podés ordenar por distintas columnas:

```bash
python -m cProfile -s cumulative ejemplo.py
python -m cProfile -s tottime ejemplo.py
python -m cProfile -s ncalls ejemplo.py
```

Opciones más comunes de `-s`:

| Valor         | Ordena por...                                      |
|---------------|-----------------------------------------------------|
| `cumulative`  | Tiempo acumulado (incluye sub-llamadas)              |
| `tottime`     | Tiempo propio (excluye sub-llamadas)                 |
| `ncalls`      | Número de llamadas                                   |
| `pcalls`      | Número de llamadas primitivas (no recursivas)        |
| `name`        | Nombre de la función                                 |
| `filename`    | Nombre de archivo                                    |
| `stdname`     | Nombre estándar (default)                            |

### Guardar los resultados en un archivo

Si querés analizar los resultados después (o visualizarlos con otra herramienta), convine guardarlos en un archivo binario en vez de solo imprimirlos:

```bash
python -m cProfile -o resultado.prof ejemplo.py
```

Esto no imprime nada en pantalla; genera `resultado.prof`, que después podés cargar con el módulo `pstats` (ver sección 2.3) o con herramientas de visualización (ver `05-visualizacion.md`).

### Pasando argumentos al script

Si tu script recibe argumentos, se los pasás normalmente después del nombre del archivo:

```bash
python -m cProfile mi_script.py --input datos.csv --verbose
```

## 2.2. Dentro del código (API programática)

Cuando querés perfilar solo **una parte** del programa (por ejemplo, una función específica, no todo el `main`), conviene usar la API directamente en el código.

### Forma clásica: enable() / disable()

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

resultado = tarea_lenta()  # código que querés medir

profiler.disable()

stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # top 10 funciones
```

### Forma moderna: context manager (Python 3.8+)

Desde Python 3.8, `cProfile.Profile` se puede usar como context manager, lo cual es más limpio:

```python
import cProfile
import pstats

with cProfile.Profile() as profiler:
    resultado = tarea_lenta()

stats = pstats.Stats(profiler).sort_stats('cumulative')
stats.print_stats(10)
```

### Usando `cProfile.run()`

Para casos simples, `cProfile.run()` acepta un string de código Python a ejecutar y perfilar:

```python
import cProfile

cProfile.run('tarea_lenta()')
```

También podés pasarle un archivo de salida como segundo argumento:

```python
cProfile.run('tarea_lenta()', 'resultado.prof')
```

Y para tener más control sobre el ordenamiento, `cProfile.runctx()` permite pasar contexto de variables globales/locales:

```python
import cProfile

n = 5
cProfile.runctx('procesar_lista(n)', globals(), locals(), 'resultado.prof')
```

## 2.3. Perfilando una función con un decorador propio

Una técnica muy común para no tener que modificar cada lugar donde llamás a una función es crear un decorador reutilizable:

```python
import cProfile
import pstats
import functools
import io

def perfilar(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        resultado = func(*args, **kwargs)
        profiler.disable()

        stream = io.StringIO()
        stats = pstats.Stats(profiler, stream=stream).sort_stats('cumulative')
        stats.print_stats(15)
        print(stream.getvalue())

        return resultado
    return wrapper


@perfilar
def procesar_datos(datos):
    return [x ** 2 for x in datos]
```

Cada vez que llamás a `procesar_datos(...)`, se imprime automáticamente el reporte de perfilado.

## 2.4. Perfilando dentro de Jupyter / IPython

Si trabajás en un notebook, IPython trae el "magic command" `%prun`, que usa cProfile por debajo:

```python
%prun tarea_lenta()
```

Para perfilar una celda completa:

```python
%%prun
resultado = procesar_lista(5)
```

## Siguiente paso

Con los resultados generados, el siguiente paso es entender bien qué significa cada columna. Continuá con **[03-interpretando-resultados.md](03-interpretando-resultados.md)**.
