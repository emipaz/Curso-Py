# Guía práctica: Recetario con Django

En esta práctica construimos un recetario con **el mismo dominio y operaciones CRUD** que las guías de Flask y FastAPI: título, categoría y descripción; listar, consultar, crear, editar y eliminar. Django y Flask presentan páginas HTML; FastAPI expondrá el mismo recurso como API JSON.

> Ejercicio local para aprender. No incluye autenticación ni está listo para publicar en producción.

## 1. Crear el proyecto

En PowerShell, crear el directorio, un entorno virtual y el proyecto:

```powershell
mkdir recetario-django
cd recetario-django
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Django
django-admin startproject config .
python manage.py startapp recetas
```

En `config/settings.py`, agregar la aplicación a `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # Aplicaciones incluidas con Django...
    "recetas.apps.RecetasConfig",
]
```

## 2. Definir el modelo

En `recetas/models.py`:

```python
from django.db import models


class Receta(models.Model):
    titulo = models.CharField(max_length=100)
    categoria = models.CharField(max_length=60)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.titulo
```

Crear y aplicar la migración:

```powershell
python manage.py makemigrations
python manage.py migrate
```

Las migraciones versionan cambios del esquema; revisá los archivos generados y guardalos junto con el código.

## 3. Habilitar la administración (opcional)

En `recetas/admin.py`:

```python
from django.contrib import admin

from .models import Receta

admin.site.register(Receta)
```

La administración sirve para gestionar datos durante el desarrollo. No reemplaza las páginas públicas del recetario.

## 4. Crear las vistas CRUD

Django puede generar formularios de modelo a partir de `fields` en sus vistas genéricas. En `recetas/views.py`:

```python
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import Receta


class ListaRecetas(ListView):
    model = Receta
    template_name = "recetas/lista.html"
    context_object_name = "recetas"


class DetalleReceta(DetailView):
    model = Receta
    template_name = "recetas/detalle.html"
    context_object_name = "receta"


class CrearReceta(CreateView):
    model = Receta
    fields = ["titulo", "categoria", "descripcion"]
    template_name = "recetas/formulario.html"
    success_url = reverse_lazy("recetas:lista")


class EditarReceta(UpdateView):
    model = Receta
    fields = ["titulo", "categoria", "descripcion"]
    template_name = "recetas/formulario.html"
    success_url = reverse_lazy("recetas:lista")


class EliminarReceta(DeleteView):
    model = Receta
    template_name = "recetas/confirmar_eliminacion.html"
    context_object_name = "receta"
    success_url = reverse_lazy("recetas:lista")
```

## 5. Conectar las URLs

Crear `recetas/urls.py`:

```python
from django.urls import path

from . import views

app_name = "recetas"

urlpatterns = [
    path("", views.ListaRecetas.as_view(), name="lista"),
    path("nueva/", views.CrearReceta.as_view(), name="crear"),
    path("<int:pk>/", views.DetalleReceta.as_view(), name="detalle"),
    path("<int:pk>/editar/", views.EditarReceta.as_view(), name="editar"),
    path("<int:pk>/eliminar/", views.EliminarReceta.as_view(), name="eliminar"),
]
```

En `config/urls.py`, incluirlas:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("recetas/", include("recetas.urls")),
]
```

Las URLs usan nombres y el espacio de nombres `recetas`; así las plantillas no dependen de rutas repetidas como cadenas.

## 6. Crear las plantillas

Crear `recetas/templates/recetas/base.html`:

```html
<!doctype html>
<html lang="es">
  <head>
    <meta charset="utf-8">
    <title>{% block title %}Recetario{% endblock %}</title>
  </head>
  <body>
    <nav><a href="{% url 'recetas:lista' %}">Recetas</a></nav>
    <main>{% block content %}{% endblock %}</main>
  </body>
</html>
```

`recetas/templates/recetas/lista.html`:

```django
{% extends "recetas/base.html" %}
{% block title %}Recetas{% endblock %}
{% block content %}
  <h1>Recetas</h1>
  <p><a href="{% url 'recetas:crear' %}">Agregar receta</a></p>
  <ul>
    {% for receta in recetas %}
      <li>
        <a href="{% url 'recetas:detalle' receta.pk %}">{{ receta.titulo }}</a>
        — {{ receta.categoria }}
      </li>
    {% empty %}
      <li>Todavía no hay recetas.</li>
    {% endfor %}
  </ul>
{% endblock %}
```

`recetas/templates/recetas/formulario.html`:

```django
{% extends "recetas/base.html" %}
{% block content %}
  <h1>Guardar receta</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Guardar</button>
  </form>
{% endblock %}
```

`recetas/templates/recetas/detalle.html`:

```django
{% extends "recetas/base.html" %}
{% block content %}
  <h1>{{ receta.titulo }}</h1>
  <p>Categoría: {{ receta.categoria }}</p>
  <p>{{ receta.descripcion|linebreaks }}</p>
  <a href="{% url 'recetas:editar' receta.pk %}">Editar</a>
  <a href="{% url 'recetas:eliminar' receta.pk %}">Eliminar</a>
{% endblock %}
```

`recetas/templates/recetas/confirmar_eliminacion.html`:

```django
{% extends "recetas/base.html" %}
{% block content %}
  <h1>Eliminar receta</h1>
  <p>¿Querés eliminar "{{ receta.titulo }}"?</p>
  <form method="post">
    {% csrf_token %}
    <button type="submit">Confirmar eliminación</button>
  </form>
  <a href="{% url 'recetas:detalle' receta.pk %}">Cancelar</a>
{% endblock %}
```

El formulario de eliminación usa POST y el token CSRF. No se elimina información con un enlace GET.

## 7. Ejecutar y probar el flujo

```powershell
python manage.py check
python manage.py migrate
python manage.py runserver
```

Abrir `http://127.0.0.1:8000/recetas/` y probar agregar, consultar, editar y eliminar una receta. `runserver` es solo para desarrollo local.

Una prueba pequeña en `recetas/tests.py`:

```python
from django.test import TestCase
from django.urls import reverse

from .models import Receta


class RecetaTests(TestCase):
    def test_lista_muestra_receta(self):
        Receta.objects.create(
            titulo="Sopa de verduras",
            categoria="Almuerzo",
            descripcion="Una receta de ejemplo.",
        )

        respuesta = self.client.get(reverse("recetas:lista"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Sopa de verduras")
```

Ejecutar las pruebas con `python manage.py test`.

## Relación con Flask y FastAPI

| Operación | Django (HTML) | Flask (HTML) | FastAPI (JSON) |
|---|---|---|---|
| Listar | `GET /recetas/` | `GET /recetas/` | `GET /recetas/` |
| Consultar una | `GET /recetas/{id}/` | `GET /recetas/{id}/` | `GET /recetas/{id}` |
| Crear | formulario `POST` | formulario `POST` | `POST /recetas/` |
| Editar | formulario `POST` | formulario `POST` | `PUT /recetas/{id}` |
| Eliminar | formulario `POST` con CSRF | formulario `POST` con CSRF | `DELETE /recetas/{id}` |

El dominio y las operaciones son equivalentes; cambia el tipo de interfaz y las convenciones del framework.

## Buenas prácticas para la entrega

- Revisar y versionar migraciones; no subir la base local `db.sqlite3` si contiene datos de prueba privados.
- Mantener `DEBUG = False` y `ALLOWED_HOSTS` configurados para producción; no usar `runserver` como servidor público.
- Mantener los tokens CSRF y el escape de plantillas; verificar permisos antes de agregar autenticación a operaciones.
- Agregar pruebas para validaciones y rutas inexistentes, además del caso exitoso.
- Las vistas CRUD de este ejercicio no requieren login. No publicarlas con datos sensibles sin agregar autenticación y autorización.

## Extensión

Agregar una búsqueda por categoría. Definí primero qué parámetro recibirá la vista y cómo se generará el enlace; usá el ORM y probá la búsqueda con una categoría con resultados y otra vacía.
