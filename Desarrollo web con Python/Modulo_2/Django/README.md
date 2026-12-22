# Notas de Django

## Idea principal

Django es un framework web de alto nivel que ofrece convenciones y herramientas integradas para construir aplicaciones completas. Es útil cuando el proyecto necesita una estructura definida, modelos de datos, formularios, autenticación o una interfaz administrativa. No es una obligación usar todas sus funciones: conviene elegirlas según el problema.

## Recorrido de una solicitud

1. El navegador envía una solicitud HTTP.
2. El sistema de URL busca el patrón correspondiente.
3. Una **vista** procesa la solicitud y, si hace falta, consulta el **modelo**.
4. La vista puede pasar datos a una **plantilla**.
5. Django devuelve una respuesta HTTP.

Django suele describir su organización como **MVT**: Modelo, Vista y Plantilla. El modelo representa datos y reglas de persistencia; la vista coordina la lógica de una solicitud; la plantilla define la presentación. Al compararlo con MVC de otros ecosistemas, no hay que asumir que los nombres corresponden uno a uno.

## Crear y ejecutar un proyecto

En una terminal, dentro del entorno virtual del proyecto:

```powershell
python -m pip install Django
django-admin startproject config .
python manage.py startapp recetas
python manage.py runserver
```

`startproject` crea la configuración del proyecto y `startapp` crea un módulo de funcionalidad. En un proyecto nuevo, revisar `INSTALLED_APPS` en `config/settings.py` y agregar `"recetas"` antes de usar sus modelos o vistas. El servidor `runserver` es para desarrollo local, no para publicar una aplicación en producción.

## Ejemplo mínimo: URL y vista

En `recetas/views.py`:

```python
from django.http import HttpResponse


def inicio(request):
    return HttpResponse("Recetario de práctica")
```

En `recetas/urls.py`:

```python
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
]
```

Luego incluir esas rutas desde `config/urls.py`:

```python
from django.urls import include, path

urlpatterns = [
    path("", include("recetas.urls")),
]
```

La ruta selecciona una vista; la vista recibe el objeto de solicitud y construye una respuesta. En una aplicación real, la vista suele renderizar una plantilla en vez de devolver texto directamente.

## Modelos y migraciones

Un modelo declara la estructura de datos en Python. Por ejemplo, una receta podría tener título y categoría. Después de cambiar un modelo, el flujo habitual es crear una migración y aplicarla:

```powershell
python manage.py makemigrations
python manage.py migrate
```

Las migraciones registran cambios en el esquema de la base de datos. No son lo mismo que los datos guardados en ella.

## Cuándo considerar Django

- El producto requiere varias áreas y una estructura compartida por el equipo.
- Hay modelos relacionados, usuarios o tareas administrativas.
- Las convenciones integradas ayudan a mantener el proyecto coherente.

## Para conversar

¿Qué partes del recetario podrían ser modelos? ¿Qué trabajo debería resolver una vista y cuál una plantilla? ¿Qué requisitos harían conveniente usar la administración de Django?

## Material complementario

- [Estructura de proyecto y buenas prácticas](02_Estructura_y_buenas_practicas.md)
- [Guía práctica: Recetario con Django](03_Guia_practica_recetario.md)

**Siguiente paso:** construir una app pequeña de recetas con una vista, una plantilla y un modelo; luego leer la documentación oficial de Django para profundizar en formularios, autenticación y pruebas.
