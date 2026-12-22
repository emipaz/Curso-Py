# Django: estructura de proyecto y buenas prácticas

Esta guía amplía las notas introductorias con una estructura de referencia para una aplicación Django de recetas. La estructura es un punto de partida: conviene agregar capas cuando el tamaño y las necesidades del proyecto las justifiquen.

## 1. Estructura inicial

Una organización convencional separa la configuración del proyecto de las aplicaciones que contienen funcionalidades:

```text
recetario/
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── recetas/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations/
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── templates/
│   │   └── recetas/
│   │       ├── lista.html
│   │       └── detalle.html
│   └── static/
│       └── recetas/
│           └── estilos.css
└── requirements.txt
```

- **Proyecto (`config/`)**: configuración compartida y rutas de entrada del sitio.
- **Aplicación (`recetas/`)**: una unidad de funcionalidad que se puede mantener separada.
- **Modelos**: estructura y reglas de los datos persistidos.
- **Vistas**: coordinación de la solicitud, la lógica necesaria y la respuesta.
- **Plantillas y archivos estáticos**: presentación HTML, CSS e imágenes.
- **Migraciones**: cambios versionados en el esquema de base de datos.

Un proyecto pequeño puede comenzar con `views.py` y `tests.py`. Si crecen, se pueden convertir en paquetes, por ejemplo `views/` o `tests/`, sin dividir archivos antes de que haya una necesidad concreta.

## 2. Rutas con nombres y espacios de nombres

En `recetas/urls.py`, asignar nombres a las rutas y declarar el espacio de nombres de la aplicación:

```python
from django.urls import path

from . import views

app_name = "recetas"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("<int:pk>/", views.detalle, name="detalle"),
]
```

Incluir las rutas de la aplicación en `config/urls.py`:

```python
from django.urls import include, path

urlpatterns = [
    path("recetas/", include("recetas.urls")),
]
```

Usar los nombres al construir enlaces evita codificar rutas repetidas en plantillas:

```django
<a href="{% url 'recetas:detalle' receta.pk %}">{{ receta.titulo }}</a>
```

## 3. Responsabilidades claras

- **Modelo**: representa los datos persistidos y sus relaciones; no debería renderizar HTML.
- **Vista**: valida el flujo de la solicitud y coordina operaciones; mantenerla enfocada.
- **Formulario**: valida y limpia entradas de usuario cuando se reciben formularios HTML.
- **Plantilla**: presenta datos; evitar consultas a la base de datos y lógica de negocio compleja.
- **Administración**: configurar `admin.py` para las tareas editoriales o administrativas, sin reemplazar la interfaz pública de la aplicación.

Ejemplo de una vista de lectura:

```python
from django.shortcuts import get_object_or_404, render

from .models import Receta


def detalle(request, pk):
    receta = get_object_or_404(Receta, pk=pk)
    return render(request, "recetas/detalle.html", {"receta": receta})
```

## 4. Buenas prácticas de datos y mantenimiento

1. **Registrar la app** en `INSTALLED_APPS` antes de depender de sus modelos o plantillas.
2. **Versionar las migraciones** junto con el código. Después de cambiar un modelo, revisar la migración generada y probarla; no editar a mano la base de datos como sustituto.
3. **Evitar consultas repetidas** al recorrer relaciones. Usar `select_related()` para relaciones de un solo objeto y `prefetch_related()` para colecciones, cuando corresponda.
4. **Nombrar rutas** y usar `reverse()` o `{% url %}` en lugar de repetir URLs como cadenas.
5. **Escribir pruebas** para modelos, vistas, formularios y permisos. El cliente de pruebas de Django permite simular solicitudes sin iniciar un servidor externo.
6. **Mantener las vistas pequeñas**. Si una regla de negocio se repite o es compleja, extraerla a una función o servicio con nombre claro.
7. **No ocultar errores** con bloques `except` amplios que devuelvan una respuesta exitosa falsa; manejar los casos esperados de forma explícita.

## 5. Seguridad y configuración

- No guardar contraseñas, claves de API ni `SECRET_KEY` en el repositorio. Leer secretos desde variables de entorno o un gestor de secretos.
- En producción, configurar `DEBUG = False` y `ALLOWED_HOSTS` para los dominios permitidos.
- Conservar el middleware CSRF y usar `{% csrf_token %}` en formularios POST renderizados por Django.
- Mantener el escape automático de las plantillas. Evitar `mark_safe` para contenido no confiable.
- Verificar autenticación y permisos en el servidor; ocultar un botón en HTML no autoriza una acción.
- No construir consultas SQL concatenando entradas de usuario. Preferir el ORM o consultas parametrizadas.
- Usar HTTPS en producción y revisar la guía de despliegue de Django para cookies, encabezados y archivos estáticos.

## 6. Flujo de trabajo sugerido

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py test
```

Ejecutar solo `makemigrations` cuando cambió el modelo; inspeccionar las migraciones generadas antes de aplicarlas. `runserver` es útil para desarrollo local, no es un servidor de producción.

## Para revisar en clase

1. ¿Qué archivos cambian al agregar una nueva página de recetas?
2. ¿Qué lógica corresponde a una vista y cuál a una plantilla?
3. ¿Por qué una ruta con nombre es preferible a repetir `"/recetas/1/"`?
4. ¿Qué ajuste de configuración cambia entre desarrollo y producción?
