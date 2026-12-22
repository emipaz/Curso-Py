# Notas de FastAPI

## Idea principal

FastAPI es un framework de Python orientado a construir APIs. Usa anotaciones de tipos para describir entradas y salidas, y se integra con Pydantic para validar y convertir datos. A partir de las rutas y los modelos puede generar documentación interactiva de la API. Las anotaciones ayudan a declarar el contrato; no sustituyen el diseño ni las pruebas.

## Instalar y ejecutar

En un entorno virtual:

```powershell
python -m pip install "fastapi[standard]"
```

Archivo `main.py`:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def inicio():
    return {"mensaje": "Hola desde FastAPI"}
```

Para desarrollo local:

```powershell
fastapi dev main.py
```

La documentación generada suele estar disponible en `/docs` y `/redoc` mientras se ejecuta la aplicación. Confirmar la dirección que informa el comando antes de abrirla.

## Parámetros de ruta y modelos de datos

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class RecetaEntrada(BaseModel):
    titulo: str
    categoria: str


@app.get("/recetas/{receta_id}")
def ver_receta(receta_id: int):
    return {"id": receta_id, "titulo": "Sopa de verduras"}


@app.post("/recetas", status_code=201)
def crear_receta(receta: RecetaEntrada):
    return {"titulo": receta.titulo, "categoria": receta.categoria}
```

`receta_id: int` declara el tipo esperado para el parámetro de ruta. `RecetaEntrada` describe el cuerpo JSON. FastAPI valida la solicitud de acuerdo con esa declaración y produce documentación basada en el contrato.

Este ejemplo devuelve datos de demostración: no guarda la receta. Para persistirla se necesita diseñar e integrar una capa de datos.

## Flask o FastAPI

- Flask es una buena opción para aprender rutas y respuestas con un núcleo pequeño, o cuando se busca flexibilidad.
- FastAPI es especialmente práctico para APIs con contratos de datos declarados, validación y documentación automática.
- La elección depende del contexto: experiencia del equipo, arquitectura, integraciones y necesidades de interfaz.

FastAPI puede devolver JSON y servir ciertos tipos de contenido mediante Starlette, pero no debe confundirse una API con una aplicación HTML completa. Si el producto necesita páginas con plantillas, hay que decidir cómo resolver esa interfaz.

## Actividad de práctica

Diseñar el modelo de entrada para una receta y proponer dos validaciones útiles. ¿Qué debería ocurrir si falta el título? ¿Qué documentación podría inspeccionar una persona que consume la API?

## Material complementario

- [Estructura de proyecto y buenas prácticas](02_Estructura_y_buenas_practicas.md)
- [Guía práctica: API de recetas con FastAPI](03_Guia_practica_recetario.md)

**Siguiente paso:** completar una API de recetas con persistencia y pruebas, leyendo la documentación oficial de FastAPI para modelos, dependencias, errores y pruebas.
