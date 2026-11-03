# 6. Buenas prácticas y errores comunes

## 6.1. El overhead de cProfile

cProfile agrega overhead porque intercepta **cada** llamada y retorno de función. Este overhead:

- Es proporcional a la **cantidad de llamadas**, no al tiempo de ejecución en sí.
- Puede ser significativo en código con recursión profunda o loops que llaman funciones millones de veces con trabajo mínimo en cada una.
- Generalmente **no distorsiona las proporciones relativas** entre funciones (si la función A tarda el doble que B en la realidad, seguramente lo siga pareciendo bajo el profiler), pero sí distorsiona el **tiempo absoluto total**.

**Conclusión práctica:** usá los resultados de cProfile para comparar funciones *entre sí* dentro de la misma corrida, no como medida absoluta y precisa de cuánto tarda tu programa en producción.

## 6.2. Errores comunes

### Perfilar código con muy poca carga de trabajo

Si perfilás una función que corre en microsegundos, el overhead del profiler puede ser mayor que el tiempo real medido, dando resultados poco confiables. Para funciones muy rápidas, es mejor usar `timeit` en vez de cProfile.

```python
import timeit
timeit.timeit(mi_funcion_rapida, number=100_000)
```

### No usar datos representativos

Perfilar con un dataset de prueba de 10 elementos cuando en producción se procesan 10 millones puede llevar a conclusiones erróneas: ciertos cuellos de botella (como problemas de complejidad algorítmica O(n²)) solo se hacen evidentes con volúmenes de datos realistas.

### Confundir tiempo de espera (I/O) con tiempo de CPU

Si tu función hace `time.sleep()`, una llamada de red, o una consulta a base de datos, ese tiempo va a aparecer como "costoso" en cProfile, pero optimizar el *código* no va a ayudar — el problema es la espera en sí (latencia de red, velocidad del disco, etc.), no cálculo. Hay que distinguir entre optimizar CPU-bound vs. I/O-bound.

### Sacar conclusiones de una sola corrida

El tiempo de ejecución puede variar entre corridas por factores externos: otros procesos en la máquina, el garbage collector, el estado del caché de disco, etc. Para conclusiones sólidas, corré el perfilado varias veces y mirá si el patrón se repite.

### Olvidar `strip_dirs()`

Sin este paso, la tabla de resultados muestra rutas absolutas larguísimas que dificultan la lectura. Es un detalle pequeño pero mejora mucho la legibilidad.

## 6.3. cProfile vs. otras herramientas

| Herramienta | Qué mide | Overhead | Cuándo usarla |
|---|---|---|---|
| **cProfile** | Tiempo por función, número de llamadas | Medio (proporcional a nº de llamadas) | Encontrar qué función es lenta, en desarrollo |
| **line_profiler** | Tiempo por **línea** dentro de una función | Alto | Cuando ya sabés qué función es lenta y necesitás saber qué línea exacta |
| **memory_profiler** | Uso de memoria por línea | Alto | Detectar fugas de memoria o uso excesivo de RAM |
| **tracemalloc** | Uso de memoria (built-in, sin instalar nada) | Bajo-medio | Alternativa nativa a memory_profiler |
| **py-spy** | Muestreo estadístico de un proceso vivo | Muy bajo | Perfilar en **producción** sin modificar código ni reiniciar el proceso |
| **timeit** | Tiempo de ejecución de un fragmento pequeño | Muy bajo | Microbenchmarks de funciones puntuales |
| **Scalene** | CPU + memoria + GPU, por línea | Bajo | Perfilado moderno todo-en-uno, buena UI |

### Ejemplo rápido con line_profiler

```bash
pip install line_profiler
```

```python
# mi_script.py
@profile  # decorador especial que agrega line_profiler al ejecutar con kernprof
def tarea_lenta():
    total = 0
    for i in range(1_000_000):
        total += i ** 2
    return total
```

```bash
kernprof -l -v mi_script.py
```

Esto muestra el tiempo **línea por línea** dentro de la función, algo que cProfile no puede hacer.

### Ejemplo rápido con py-spy (perfilado en producción)

```bash
pip install py-spy
py-spy top --pid 12345          # ver en vivo qué funciones consumen más tiempo
py-spy dump --pid 12345         # capturar un snapshot del estado actual
py-spy record -o perfil.svg --pid 12345   # grabar un flame graph
```

`py-spy` no requiere modificar el código ni reiniciar el proceso, porque funciona por muestreo externo (attachea al proceso). Es la opción recomendada para diagnosticar problemas en un servidor en producción sin agregar overhead significativo.

## 6.4. Checklist antes de optimizar

1. ¿Medí primero, o estoy optimizando por intuición? → Medí siempre primero.
2. ¿El cuello de botella es CPU o I/O? → cProfile ayuda con CPU-bound; para I/O-bound, mirá latencias de red/DB.
3. ¿Estoy perfilando con datos representativos del caso real?
4. ¿La función que quiero optimizar tiene `tottime` alto, o solo `cumtime` alto porque agrupa otras funciones?
5. Después de optimizar, ¿volví a perfilar para confirmar la mejora?

## Siguiente paso

Para ver todo esto aplicado a casos reales, seguí con **[07-ejemplos-practicos.md](07-ejemplos-practicos.md)**.
