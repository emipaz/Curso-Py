# Guía práctica: Recetario con Flask

En esta práctica construimos un recetario con **el mismo dominio y operaciones CRUD** que las guías de Django y FastAPI: título, categoría y descripción; listar, consultar, crear, editar y eliminar. Flask y Django presentan páginas HTML; FastAPI expondrá el mismo recurso como API JSON.

> Ejercicio local para aprender. Usa SQLite y Flask-WTF para formularios protegidos contra CSRF. No incluye autenticación ni está listo para publicar en producción.

## 1. Crear el proyecto

En PowerShell:

```powershell
mkdir recetario-flask
cd recetario-flask
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Flask Flask-WTF
mkdir recetario
mkdir recetario\templates
```

Crear esta estructura:

```text
recetario-flask/
├── recetario/
│   ├── __init__.py
│   ├── db.py
│   ├── extensions.py
│   ├── recetas.py
│   └── templates/
│       ├── base.html
│       └── recetas/
│           ├── lista.html
│           ├── formulario.html
│           └── detalle.html
└── instance/                 # Flask la crea al iniciar
```

Antes de ejecutar, crear una clave temporal para el entorno local:

```powershell
$env:FLASK_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

No guardes esa clave en el código ni en Git. En producción, usar configuración segura y un gestor de secretos.

## 2. Fábrica y extensión CSRF

En `recetario/extensions.py`:

```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()
```

En `recetario/__init__.py`:

```python
import os
from pathlib import Path

from flask import Flask

from .extensions import csrf


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY"),
        DATABASE=str(Path(app.instance_path) / "recetario.sqlite3"),
    )

    if test_config is not None:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Definí FLASK_SECRET_KEY antes de iniciar la app.")

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    csrf.init_app(app)

    from .db import close_db, init_db
    from .recetas import bp

    app.teardown_appcontext(close_db)
    app.register_blueprint(bp)

    with app.app_context():
        init_db()

    return app
```

La fábrica permite crear la aplicación con configuración distinta para pruebas. El Blueprint agrupa las rutas del recetario.

## 3. Crear la base SQLite

En `recetario/db.py`:

```python
import sqlite3

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    get_db().execute(
        """
        CREATE TABLE IF NOT EXISTS recetas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descripcion TEXT NOT NULL DEFAULT ''
        )
        """
    )
    get_db().commit()
```

La conexión se abre por contexto de aplicación y se cierra al terminar la solicitud. Las consultas de escritura que siguen usan parámetros `?`, no concatenan datos recibidos en SQL.

## 4. Implementar rutas CRUD

En `recetario/recetas.py`:

```python
from flask import Blueprint, abort, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("recetas", __name__, url_prefix="/recetas")


def buscar_receta(receta_id):
    receta = get_db().execute(
        "SELECT id, titulo, categoria, descripcion FROM recetas WHERE id = ?",
        (receta_id,),
    ).fetchone()
    if receta is None:
        abort(404)
    return receta


@bp.get("/")
def lista():
    recetas = get_db().execute(
        "SELECT id, titulo, categoria, descripcion FROM recetas ORDER BY id DESC"
    ).fetchall()
    return render_template("recetas/lista.html", recetas=recetas)


@bp.get("/<int:receta_id>/")
def detalle(receta_id):
    return render_template(
        "recetas/detalle.html",
        receta=buscar_receta(receta_id),
    )


@bp.route("/nueva/", methods=["GET", "POST"])
def crear():
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not titulo or not categoria:
            return render_template(
                "recetas/formulario.html",
                receta=None,
                error="Título y categoría son obligatorios.",
            ), 400

        db = get_db()
        db.execute(
            "INSERT INTO recetas (titulo, categoria, descripcion) VALUES (?, ?, ?)",
            (titulo, categoria, descripcion),
        )
        db.commit()
        return redirect(url_for("recetas.lista"))

    return render_template("recetas/formulario.html", receta=None)


@bp.route("/<int:receta_id>/editar/", methods=["GET", "POST"])
def editar(receta_id):
    receta = buscar_receta(receta_id)
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not titulo or not categoria:
            return render_template(
                "recetas/formulario.html",
                receta=receta,
                error="Título y categoría son obligatorios.",
            ), 400

        db = get_db()
        db.execute(
            """
            UPDATE recetas
            SET titulo = ?, categoria = ?, descripcion = ?
            WHERE id = ?
            """,
            (titulo, categoria, descripcion, receta_id),
        )
        db.commit()
        return redirect(url_for("recetas.detalle", receta_id=receta_id))

    return render_template("recetas/formulario.html", receta=receta)


@bp.post("/<int:receta_id>/eliminar/")
def eliminar(receta_id):
    buscar_receta(receta_id)
    db = get_db()
    db.execute("DELETE FROM recetas WHERE id = ?", (receta_id,))
    db.commit()
    return redirect(url_for("recetas.lista"))
```

Las rutas POST reciben y validan datos del servidor. La consulta de detalle devuelve 404 si no existe el identificador; la eliminación no usa GET.

## 5. Crear las plantillas

En `recetario/templates/base.html`:

```html
<!doctype html>
<html lang="es">
  <head>
    <meta charset="utf-8">
    <title>{% block title %}Recetario{% endblock %}</title>
  </head>
  <body>
    <nav><a href="{{ url_for('recetas.lista') }}">Recetas</a></nav>
    <main>{% block content %}{% endblock %}</main>
  </body>
</html>
```

En `recetario/templates/recetas/lista.html`:

```html
{% extends "base.html" %}
{% block content %}
  <h1>Recetas</h1>
  <p><a href="{{ url_for('recetas.crear') }}">Agregar receta</a></p>
  <ul>
    {% for receta in recetas %}
      <li>
        <a href="{{ url_for('recetas.detalle', receta_id=receta['id']) }}">
          {{ receta['titulo'] }}
        </a>
        — {{ receta['categoria'] }}
      </li>
    {% else %}
      <li>Todavía no hay recetas.</li>
    {% endfor %}
  </ul>
{% endblock %}
```

En `recetario/templates/recetas/formulario.html`:

```html
{% extends "base.html" %}
{% block content %}
  <h1>{{ "Editar" if receta else "Nueva" }} receta</h1>
  {% if error %}<p role="alert">{{ error }}</p>{% endif %}
  <form method="post">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <label for="titulo">Título</label>
    <input id="titulo" name="titulo" required
           value="{{ receta['titulo'] if receta else '' }}">

    <label for="categoria">Categoría</label>
    <input id="categoria" name="categoria" required
           value="{{ receta['categoria'] if receta else '' }}">

    <label for="descripcion">Descripción</label>
    <textarea id="descripcion" name="descripcion">{{ receta['descripcion'] if receta else '' }}</textarea>
    <button type="submit">Guardar</button>
  </form>
{% endblock %}
```

En `recetario/templates/recetas/detalle.html`:

```html
{% extends "base.html" %}
{% block content %}
  <h1>{{ receta['titulo'] }}</h1>
  <p>Categoría: {{ receta['categoria'] }}</p>
  <p>{{ receta['descripcion'] }}</p>
  <a href="{{ url_for('recetas.editar', receta_id=receta['id']) }}">Editar</a>
  <form method="post"
        action="{{ url_for('recetas.eliminar', receta_id=receta['id']) }}">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <button type="submit">Eliminar</button>
  </form>
{% endblock %}
```

Jinja escapa los valores al renderizar HTML. Mantener el escape y no marcar como seguro texto ingresado por usuarios.

## 6. Ejecutar y probar el flujo

Desde la raíz del proyecto:

```powershell
python -m flask --app "recetario:create_app" run --debug
```

Abrir `http://127.0.0.1:5000/recetas/` y probar las cuatro operaciones. En el formulario, el navegador envía POST y Flask valida los campos antes de escribir en SQLite.

Para una prueba automatizada, crear la app con `create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": ruta_temporal})` y usar `app.test_client()`. En pruebas se puede desactivar CSRF con `WTF_CSRF_ENABLED=False`; no hacerlo en una configuración de producción.

## Relación con Django y FastAPI

| Operación | Django (HTML) | Flask (HTML) | FastAPI (JSON) |
|---|---|---|---|
| Listar | `GET /recetas/` | `GET /recetas/` | `GET /recetas/` |
| Consultar una | `GET /recetas/{id}/` | `GET /recetas/{id}/` | `GET /recetas/{id}` |
| Crear | formulario `POST` | formulario `POST` | `POST /recetas/` |
| Editar | formulario `POST` | formulario `POST` | `PUT /recetas/{id}` |
| Eliminar | formulario `POST` con CSRF | formulario `POST` con CSRF | `DELETE /recetas/{id}` |

## Buenas prácticas para la entrega

- Mantener consultas SQL parametrizadas y validar título y categoría en el servidor.
- No guardar `FLASK_SECRET_KEY` en el repositorio. El modo `--debug` es solo para desarrollo.
- Proteger formularios con CSRF; Flask-WTF se instala explícitamente porque Flask no incluye esa protección para todos los formularios.
- Separar configuración y funcionalidades con fábrica y Blueprint cuando el proyecto crece.
- La app no tiene autenticación. No publicarla con datos sensibles sin definir usuarios, permisos y protección contra abuso.
- Para producción, usar un servidor WSGI adecuado y configuración específica del entorno.

## Extensión

Agregar un filtro por categoría y una página de confirmación antes de eliminar. Escribir pruebas para el filtro vacío, un identificador inexistente y un formulario inválido.
