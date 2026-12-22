# Guía práctica: API de recetas con FastAPI

En esta práctica construimos el mismo recetario que en las guías de Django y Flask: título, categoría y descripción; listar, consultar, crear, editar y eliminar. Django y Flask muestran páginas HTML; FastAPI ofrece los mismos casos de uso mediante una **API JSON**.

> Ejercicio local para aprender. Usa SQLite, no incluye autenticación y no está listo para publicar en producción.

## 1. Crear el proyecto

En PowerShell:

```powershell
mkdir recetario-fastapi
cd recetario-fastapi
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "fastapi[standard]"
mkdir app
```

Crear esta estructura:

```text
recetario-fastapi/
├── app/
│   ├── __init__.py
│   ├── db.py
│   ├── main.py
│   ├── routes.py
│   └── schemas.py
└── tests/
```

## 2. Preparar SQLite

En `app/db.py`:

```python
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(
    os.environ.get(
        "RECETAS_DB",
        Path(__file__).resolve().parent.parent / "recetario.sqlite3",
    )
)


@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    with connection() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS recetas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                categoria TEXT NOT NULL,
                descripcion TEXT NOT NULL DEFAULT ''
            )
            """
        )
```

Los valores de entrada se enviarán como parámetros SQL, no concatenados dentro de las consultas.

## 3. Definir los contratos de la API

En `app/schemas.py`:

```python
from pydantic import BaseModel, Field, field_validator


class RecetaEntrada(BaseModel):
    titulo: str = Field(min_length=1, max_length=100)
    categoria: str = Field(min_length=1, max_length=60)
    descripcion: str = Field(default="", max_length=2000)

    @field_validator("titulo", "categoria")
    @classmethod
    def quitar_espacios_y_validar(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("El campo no puede quedar vacío.")
        return valor


class RecetaSalida(RecetaEntrada):
    id: int
```

`RecetaEntrada` valida y normaliza lo que recibe el endpoint. `RecetaSalida` agrega el identificador público. Separar modelos evita exponer por accidente campos internos si el almacenamiento cambia.

## 4. Implementar los endpoints CRUD

En `app/routes.py`:

```python
from fastapi import APIRouter, HTTPException, Response, status

from app.db import connection
from app.schemas import RecetaEntrada, RecetaSalida

router = APIRouter()


def buscar_receta(db, receta_id: int):
    fila = db.execute(
        "SELECT id, titulo, categoria, descripcion FROM recetas WHERE id = ?",
        (receta_id,),
    ).fetchone()
    if fila is None:
        raise HTTPException(status_code=404, detail="No se encontró la receta.")
    return dict(fila)


@router.get("/", response_model=list[RecetaSalida])
def listar_recetas():
    with connection() as db:
        filas = db.execute(
            "SELECT id, titulo, categoria, descripcion FROM recetas ORDER BY id DESC"
        ).fetchall()
    return [dict(fila) for fila in filas]


@router.get("/{receta_id}", response_model=RecetaSalida)
def ver_receta(receta_id: int):
    with connection() as db:
        return buscar_receta(db, receta_id)


@router.post(
    "/",
    response_model=RecetaSalida,
    status_code=status.HTTP_201_CREATED,
)
def crear_receta(entrada: RecetaEntrada):
    with connection() as db:
        cursor = db.execute(
            """
            INSERT INTO recetas (titulo, categoria, descripcion)
            VALUES (?, ?, ?)
            """,
            (entrada.titulo, entrada.categoria, entrada.descripcion),
        )
        return buscar_receta(db, cursor.lastrowid)


@router.put("/{receta_id}", response_model=RecetaSalida)
def editar_receta(receta_id: int, entrada: RecetaEntrada):
    with connection() as db:
        buscar_receta(db, receta_id)
        db.execute(
            """
            UPDATE recetas
            SET titulo = ?, categoria = ?, descripcion = ?
            WHERE id = ?
            """,
            (entrada.titulo, entrada.categoria, entrada.descripcion, receta_id),
        )
        return buscar_receta(db, receta_id)


@router.delete("/{receta_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_receta(receta_id: int):
    with connection() as db:
        cursor = db.execute("DELETE FROM recetas WHERE id = ?", (receta_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="No se encontró la receta.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

Los endpoints son funciones síncronas porque usan `sqlite3`, que es una biblioteca síncrona. No envolver una llamada bloqueante en `async def` pensando que se vuelve asíncrona.

## 5. Crear la aplicación y arrancar la base

En `app/main.py`:

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routes import router as recetas_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Recetario API", lifespan=lifespan)
app.include_router(recetas_router, prefix="/recetas", tags=["recetas"])
```

El `lifespan` inicializa el esquema al iniciar la app. En una aplicación real, el ciclo de vida también debe gestionar conexiones y clientes externos.

## 6. Ejecutar y probar desde la documentación

Desde la raíz del proyecto:

```powershell
fastapi dev app/main.py
```

Abrir la dirección local indicada en la terminal y agregar `/docs`. Probar las operaciones en este orden:

| Operación | Método y ruta | Resultado esperado |
|---|---|---|
| Listar | `GET /recetas/` | `200` y una lista JSON |
| Crear | `POST /recetas/` | `201` y la receta creada |
| Consultar | `GET /recetas/{receta_id}` | `200`; `404` si no existe |
| Editar | `PUT /recetas/{receta_id}` | `200` con los datos actualizados |
| Eliminar | `DELETE /recetas/{receta_id}` | `204` sin cuerpo; `404` si no existía |

Para crear una receta, enviar un JSON como:

```json
{
  "titulo": "Sopa de verduras",
  "categoria": "Almuerzo",
  "descripcion": "Una receta de ejemplo."
}
```

FastAPI genera `/docs` y `/redoc` desde las rutas y los modelos declarados. La documentación ayuda a explorar el contrato; no autentica a quien accede.

## Relación con Django y Flask

| Operación | Django (HTML) | Flask (HTML) | FastAPI (JSON) |
|---|---|---|---|
| Listar | `GET /recetas/` | `GET /recetas/` | `GET /recetas/` |
| Consultar una | `GET /recetas/{id}/` | `GET /recetas/{id}/` | `GET /recetas/{id}` |
| Crear | formulario `POST` | formulario `POST` | `POST /recetas/` |
| Editar | formulario `POST` | formulario `POST` | `PUT /recetas/{id}` |
| Eliminar | formulario `POST` con CSRF | formulario `POST` con CSRF | `DELETE /recetas/{id}` |

El recurso es el mismo; Django y Flask sirven páginas para personas, mientras que esta práctica FastAPI expone datos para clientes que consumen una API.

## Buenas prácticas para la entrega

- Mantener separados los modelos de entrada y salida; declarar límites y códigos de estado.
- Usar consultas parametrizadas y devolver `404` cuando el recurso no existe.
- No confundir documentación OpenAPI con autenticación o autorización.
- Guardar secretos en variables de entorno; no exponer detalles internos en errores.
- Para pruebas automatizadas, usar una base temporal y comprobar estados, esquemas, validaciones y casos inexistentes.
- Esta API no tiene autenticación. No publicarla con datos sensibles sin definir y probar autorización.

## Extensión

Agregar un filtro por categoría y una ruta para buscar por texto. Documentar los parámetros y probar coincidencias, resultados vacíos y entradas inválidas desde `/docs`.
