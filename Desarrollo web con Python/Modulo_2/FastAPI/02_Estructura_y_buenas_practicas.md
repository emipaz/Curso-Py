# FastAPI: estructura de proyecto y buenas prácticas

FastAPI facilita crear APIs con contratos de datos declarados. Una separación ligera entre rutas, esquemas, configuración y lógica ayuda a mantener esos contratos claros. No hace falta adoptar una arquitectura compleja para una API pequeña.

## 1. Estructura de referencia

```text
recetario-api/
├── pyproject.toml
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   └── config.py
│   ├── api/
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── recetas.py
│   ├── schemas/
│   │   └── receta.py
│   ├── services/
│   └── db/
└── tests/
    ├── conftest.py
    └── test_recetas.py
```

- **`main.py`**: crea la instancia de FastAPI e incluye routers.
- **`api/routes/`**: define operaciones HTTP y coordina la solicitud.
- **`schemas/`**: modelos Pydantic para entradas y salidas de la API.
- **`services/`**: reglas de negocio reutilizables, si hacen falta.
- **`db/`**: sesiones y acceso a persistencia, cuando la aplicación usa una base de datos.
- **`tests/`**: pruebas de endpoints y reglas de negocio.

Se puede empezar con `main.py` y un router. Extraer módulos cuando la separación ayude a navegar y probar el código, no solo para llenar carpetas.

## 2. Routers y modelos de solicitud/respuesta

`app/main.py`:

```python
from fastapi import FastAPI

from app.api.routes.recetas import router as recetas_router

app = FastAPI(title="Recetario API")
app.include_router(recetas_router, prefix="/recetas", tags=["recetas"])
```

`app/schemas/receta.py`:

```python
from pydantic import BaseModel, Field


class RecetaEntrada(BaseModel):
    titulo: str = Field(min_length=1, max_length=120)
    categoria: str = Field(min_length=1, max_length=60)


class RecetaSalida(BaseModel):
    id: int
    titulo: str
    categoria: str
```

`app/api/routes/recetas.py`:

```python
from fastapi import APIRouter, status

from app.schemas.receta import RecetaEntrada, RecetaSalida

router = APIRouter()


@router.post("/", response_model=RecetaSalida, status_code=status.HTTP_201_CREATED)
def crear_receta(entrada: RecetaEntrada) -> RecetaSalida:
    # Demostración: una aplicación real guardaría la receta.
    return RecetaSalida(id=1, titulo=entrada.titulo, categoria=entrada.categoria)
```

`response_model` declara qué campos se devuelven y alimenta la documentación OpenAPI. El ejemplo usa un identificador fijo y no persiste datos; debe conectarse a una capa de datos antes de usarse como aplicación real.

## 3. Buenas prácticas de diseño

1. **Separar modelos de entrada y salida** cuando los campos públicos no deban coincidir con el modelo interno o de base de datos.
2. **Declarar tipos, restricciones y códigos de estado** para que el contrato de la API sea comprensible.
3. **Mantener los endpoints pequeños**: validar el contrato, llamar a la lógica necesaria y construir la respuesta.
4. **Usar `APIRouter`** para agrupar recursos y mantener prefijos/tags en el montaje desde `main.py`.
5. **Inyectar dependencias con `Depends`** para recursos compartidos como una sesión de base de datos o el usuario autenticado; no crear conexiones globales por solicitud.
6. **Usar `HTTPException`** para errores esperados de una operación y evitar respuestas exitosas con forma de error.
7. **Probar el contrato**: verificar estado, campos y casos inválidos, no solo que el endpoint responda.
8. **Versionar la API** cuando haya necesidad de mantener contratos incompatibles, por ejemplo con un prefijo `/api/v1`.

## 4. `async` y operaciones de entrada/salida

- Usar `async def` cuando las bibliotecas llamadas ofrezcan operaciones verdaderamente asíncronas y se necesite `await`.
- Un cliente de base de datos o HTTP síncrono no se vuelve asíncrono por envolverlo en `async def`; una llamada bloqueante puede detener el event loop.
- Una función `def` puede ser apropiada con bibliotecas síncronas; elegir según las dependencias y el perfil de carga.
- Mantener explícito el ciclo de vida de clientes y conexiones para abrirlos y cerrarlos de forma apropiada.

## 5. Configuración, seguridad y errores

- Guardar secretos en variables de entorno o en un gestor de secretos; no incluirlos en el código ni en Git.
- Validar entradas con modelos Pydantic, pero verificar también reglas de negocio, permisos y estado de los datos.
- Exponer solo campos necesarios mediante esquemas de salida; no serializar directamente objetos internos con datos sensibles.
- Aplicar autenticación y autorización en el servidor; una ruta no es privada por no aparecer en la documentación.
- No devolver trazas, contraseñas ni detalles internos de infraestructura en mensajes de error.
- Configurar CORS solo para los orígenes necesarios si una aplicación de navegador consume la API; CORS no reemplaza autenticación.
- Mantener la documentación `/docs` y `/redoc` de acuerdo con la política de despliegue del servicio; no asumir que estar documentado equivale a estar autorizado.

## 6. Pruebas sugeridas

FastAPI ofrece `TestClient` para simular solicitudes en pruebas:

```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_crear_receta():
    respuesta = client.post(
        "/recetas/",
        json={"titulo": "Sopa de verduras", "categoria": "Almuerzo"},
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["titulo"] == "Sopa de verduras"
```

Además del caso válido, probar datos inválidos, recursos inexistentes, permisos y dependencias reemplazadas en pruebas. La persistencia del ejemplo debe añadirse antes de probar comportamiento con base de datos.

## Para revisar en clase

1. ¿Por qué separar `RecetaEntrada` de `RecetaSalida`?
2. ¿Qué información aporta `response_model`?
3. ¿Cuándo elegirías `async def` y cuándo `def`?
4. ¿Qué aspecto del contrato revisarías en una prueba además del código de estado?
