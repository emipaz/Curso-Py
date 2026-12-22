# Notas de Flask

## Idea principal

Flask ofrece un núcleo pequeño para aplicaciones web WSGI. El equipo decide cómo organizar el proyecto y qué extensiones agregar. Esa libertad es útil para aprender el ciclo web, crear servicios pequeños o adaptar la arquitectura a requisitos concretos; también implica tomar decisiones que otros frameworks ya proponen.

## Crear y ejecutar una aplicación

En una terminal, dentro del entorno virtual:

```powershell
python -m pip install Flask
```

Archivo `app.py`:

```python
from flask import Flask

app = Flask(__name__)


@app.get("/")
def inicio():
    return "Hola desde Flask"
```

Para desarrollo local:

```powershell
python -m flask --app app run --debug
```

El modo de depuración es solo para desarrollo. No se debe exponer un servidor de desarrollo con depuración a Internet.

## Rutas, parámetros y métodos

Una ruta asocia una URL y uno o más métodos HTTP con una función vista:

```python
@app.get("/recetas/<int:receta_id>")
def ver_receta(receta_id):
    return {"id": receta_id, "titulo": "Sopa de verduras"}
```

El convertidor `int` acepta un segmento numérico; Flask responde con un error de ruta si el valor no coincide. Para crear un recurso mediante JSON:

```python
from flask import request


@app.post("/api/recetas")
def crear_receta():
    datos = request.get_json(silent=True) or {}
    titulo = datos.get("titulo", "").strip()
    if not titulo:
        return {"error": "El título es obligatorio"}, 400
    return {"titulo": titulo}, 201
```

Una respuesta combina un cuerpo y un estado HTTP. `201` indica creación; `400` comunica que la solicitud no pasó una validación. En una aplicación real también se definen límites, validaciones y manejo de errores apropiados.

## Plantillas

Flask integra Jinja para renderizar HTML. La ruta prepara los datos y la plantilla los presenta:

```python
from flask import render_template


@app.get("/recetas")
def listar_recetas():
    recetas = [{"titulo": "Sopa de verduras"}]
    return render_template("recetas.html", recetas=recetas)
```

El archivo `templates/recetas.html`:

```html
<h1>Recetas</h1>
<ul>
  {% for receta in recetas %}
    <li>{{ receta.titulo }}</li>
  {% endfor %}
</ul>
```

## Organización al crecer

- Mantener separadas rutas, lógica de dominio, acceso a datos y plantillas.
- Usar Blueprints para agrupar áreas de la aplicación.
- Elegir extensiones solo cuando resuelvan una necesidad concreta.
- Proteger secretos con configuración externa al código y no incluirlos en Git.
- Probar rutas con `app.test_client()` para no tener que abrir un servidor durante cada prueba.

## Actividad de práctica

Ampliar el recetario del notebook: agregar una ruta de detalle con parámetro entero y una ruta `POST` que valide el título. Probar tanto una entrada válida como una inválida y justificar el estado HTTP.

## Material complementario

- [Estructura de proyecto y buenas prácticas](02_Estructura_y_buenas_practicas.md)
- [Guía práctica: Recetario con Flask](03_Guia_practica_recetario.md)

**Siguiente paso:** consultar `06_Tu_primer_flask.md` y `08_enrutamiento_platillas.md` en la carpeta del Módulo 2; después, implementar la misma funcionalidad con plantillas en archivos.
