# Flask: estructura de proyecto y buenas prácticas

Flask deja decisiones de organización en manos del equipo. Para una aplicación que empieza a crecer, una **fábrica de aplicaciones** y **Blueprints** ayudan a separar configuración y funcionalidades. Para un ejemplo pequeño de una sola ruta, un único archivo sigue siendo válido.

## 1. Estructura de referencia

```text
recetario/
├── pyproject.toml
├── src/
│   └── recetario/
│       ├── __init__.py
│       ├── config.py
│       ├── recetas/
│       │   ├── __init__.py
│       │   └── routes.py
│       ├── services/
│       ├── templates/
│       │   ├── base.html
│       │   └── recetas/
│       │       ├── lista.html
│       │       └── detalle.html
│       └── static/
│           └── estilos.css
└── tests/
    ├── conftest.py
    └── test_recetas.py
```

- **`__init__.py`**: fábrica `create_app()` y registro de Blueprints.
- **Blueprint de recetas**: rutas relacionadas agrupadas bajo un módulo.
- **`services/`**: reglas de negocio reutilizables si la aplicación las necesita.
- **`templates/` y `static/`**: HTML Jinja y archivos servidos al navegador.
- **`tests/`**: pruebas de rutas, servicios y casos de error.

No es obligatorio crear una carpeta por cada capa desde el primer día. Empezá simple y separá responsabilidades cuando mejore la claridad o el mantenimiento.

## 2. Fábrica de aplicación y Blueprint

`src/recetario/__init__.py`:

```python
import os

from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(SECRET_KEY=os.environ.get("SECRET_KEY"))

    if test_config is not None:
        app.config.update(test_config)

    from .recetas import bp as recetas_bp

    app.register_blueprint(recetas_bp)
    return app
```

`src/recetario/recetas/__init__.py`:

```python
from flask import Blueprint

bp = Blueprint("recetas", __name__, url_prefix="/recetas")

from . import routes
```

`src/recetario/recetas/routes.py`:

```python
from flask import render_template

from . import bp


@bp.get("/")
def lista():
    recetas = [{"id": 1, "titulo": "Sopa de verduras"}]
    return render_template("recetas/lista.html", recetas=recetas)
```

La importación de `routes` después de crear el Blueprint registra sus rutas. A medida que el proyecto crece, mantener explícito el registro y evitar importaciones circulares.

## 3. Responsabilidades

- **Ruta**: conecta URL y método HTTP con una función.
- **Vista**: recibe la solicitud, coordina y devuelve una respuesta; mantenerla corta.
- **Servicio**: encapsula reglas de negocio que tienen sentido fuera de una ruta.
- **Plantilla**: presenta datos y no ejecuta consultas ni reglas complejas.
- **Capa de datos**: aislada tras funciones o repositorios solo si el proyecto necesita esa separación.

Usar `url_for("recetas.lista")` en lugar de escribir rutas manualmente al generar enlaces. El nombre del endpoint de un Blueprint incluye el nombre del Blueprint.

## 4. Buenas prácticas

1. **Usar la fábrica** para crear aplicaciones con configuraciones distintas en pruebas y ejecución local.
2. **Agrupar rutas relacionadas** con Blueprints; no convertir cada función en una abstracción innecesaria.
3. **Validar entradas en el servidor** y devolver estados HTTP coherentes. No confiar solo en validaciones HTML del navegador.
4. **Mantener las vistas enfocadas**; no mezclar acceso a datos, reglas de negocio y HTML extenso en la misma función.
5. **Probar con `app.test_client()`** y configurar `TESTING=True` en la instancia de prueba.
6. **Manejar errores esperados** con respuestas explícitas y registrar fallos inesperados; evitar capturar todas las excepciones y devolver `200`.
7. **Gestionar dependencias** en `pyproject.toml` o en el archivo de dependencias del proyecto, no instalarlas globalmente por costumbre.
8. **Nombrar rutas y endpoints** con claridad y usar `url_for()` para generar URLs.

## 5. Configuración y seguridad

- Leer secretos desde el entorno o un gestor de secretos; no incluir claves en el código ni en Git.
- Configurar una `SECRET_KEY` robusta si la aplicación usa sesiones o formularios protegidos.
- No ejecutar `--debug` ni el servidor de desarrollo de Flask en producción.
- Usar la protección CSRF para formularios de sesión; Flask por sí solo no activa protección CSRF para todos los formularios.
- Conservar el escape automático de Jinja y no marcar como seguro contenido recibido de usuarios.
- Comprobar autorización del lado del servidor para cada operación protegida.
- Restringir `DEBUG` en producción y desplegar mediante un servidor WSGI adecuado, siguiendo la documentación oficial.

## 6. Pruebas mínimas

Un test puede crear la app en modo de pruebas y consultar una ruta:

```python
def test_inicio(client):
    respuesta = client.get("/recetas/")
    assert respuesta.status_code == 200
```

La fixture `client` normalmente se define en `tests/conftest.py` usando `create_app({"TESTING": True})`. Agregar pruebas para entradas inválidas, recursos inexistentes y permisos, además del caso exitoso.

## Para revisar en clase

1. ¿Qué problema resuelve `create_app()`?
2. ¿Cuándo conviene separar lógica en un servicio?
3. ¿Qué diferencia hay entre `url_for()` y escribir una URL fija?
4. ¿Qué configuración no debería activarse en producción?
