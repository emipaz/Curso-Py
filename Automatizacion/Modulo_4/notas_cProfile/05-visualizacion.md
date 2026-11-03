# 5. Visualización de resultados

Leer tablas de texto es útil, pero para proyectos grandes con cientos de funciones, una visualización gráfica ayuda mucho a encontrar patrones rápidamente. Estas son las herramientas más usadas.

## 5.1. snakeviz

**snakeviz** es la opción más popular y sencilla. Genera un gráfico interactivo tipo "icicle" (o "sunburst") en el navegador, donde el ancho de cada bloque representa el tiempo relativo.

### Instalación

```bash
pip install snakeviz
```

### Uso

```bash
# Primero generá el archivo .prof
python -m cProfile -o resultado.prof mi_script.py

# Después abrilo con snakeviz
snakeviz resultado.prof
```

Esto abre automáticamente una pestaña del navegador con la visualización. Podés:

- Hacer zoom/click en cualquier bloque para ver el detalle de esa rama.
- Cambiar entre vista "Icicle" y "Sunburst".
- Ordenar la tabla inferior por cualquier columna (igual que en `pstats`).

Es ideal para una primera exploración visual de dónde se concentra el tiempo.

## 5.2. gprof2dot + Graphviz

**gprof2dot** convierte los resultados en un grafo de llamadas (call graph) en formato de imagen, mostrando qué función llama a cuál y con qué peso relativo.

### Instalación

```bash
pip install gprof2dot
# Graphviz debe estar instalado en el sistema operativo
# Ubuntu/Debian: sudo apt install graphviz
# macOS: brew install graphviz
```

### Uso

```bash
python -m cProfile -o resultado.prof mi_script.py
gprof2dot -f pstats resultado.prof | dot -Tpng -o grafico.png
```

Esto genera una imagen PNG con el grafo completo de llamadas, coloreado según el porcentaje de tiempo (rojo = más caliente, azul = menos). Es especialmente útil para entender la **estructura** del programa, no solo los números.

## 5.3. tuna

**tuna** es otra herramienta de visualización web, originalmente pensada para perfilar tiempos de importación de módulos, pero también soporta archivos de cProfile.

```bash
pip install tuna
python -m cProfile -o resultado.prof mi_script.py
tuna resultado.prof
```

## 5.4. Comparación rápida

| Herramienta  | Tipo de vista                | Instalación extra   | Mejor para...                              |
|--------------|-------------------------------|----------------------|---------------------------------------------|
| `pstats` (texto) | Tabla de texto               | No (viene con Python) | Consultas rápidas, scripts automatizados     |
| snakeviz     | Icicle / Sunburst interactivo | `pip install snakeviz` | Exploración visual rápida en el navegador   |
| gprof2dot    | Grafo de llamadas (imagen)    | `pip install gprof2dot` + Graphviz | Entender la estructura y relaciones entre funciones |
| tuna         | Vista web alternativa         | `pip install tuna`    | Alternativa a snakeviz, útil también para imports |

## 5.5. Ejemplo de flujo completo recomendado

```bash
# 1. Generar el archivo de perfilado
python -m cProfile -o resultado.prof mi_script.py

# 2. Primer vistazo rápido en texto
python -c "
import pstats
p = pstats.Stats('resultado.prof')
p.strip_dirs().sort_stats('cumulative').print_stats(10)
"

# 3. Si hace falta profundizar, visualizar
snakeviz resultado.prof
```

## Siguiente paso

Antes de perfilar en serio, conviene conocer los errores más comunes y cuándo cProfile NO es la herramienta correcta. Seguí con **[06-buenas-practicas.md](06-buenas-practicas.md)**.
