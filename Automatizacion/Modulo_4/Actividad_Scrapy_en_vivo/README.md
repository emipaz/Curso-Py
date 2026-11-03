# Actividad en vivo: Scrapy en español

Este material acompaña `../Actividad_Scrapy_en_vivo.ipynb` y proporciona un proyecto Scrapy ejecutable, localizado a partir de la actividad fuente `../11_Actividad_Scrapy.md`. Las preguntas interactivas están en `../Actividad_Scrapy_en_vivo_preguntas.json` y usan el módulo compartido `quiz/quiz.py` del repositorio.

## Preparación

Abrí esta carpeta (`proyecto_citas_es`) en VS Code y abrí una terminal integrada en ella. Si usás el entorno del repositorio, instalá/sincronizá sus dependencias desde la raíz:

```powershell
uv sync
```

También podés instalar Scrapy en el entorno activo de forma independiente:

```powershell
python -m pip install scrapy
```

Verificá que Scrapy esté disponible:
l
```powershell
python -m scrapy version
python -m scrapy list
```

El segundo comando muestra el nombre de la araña: `citas`.

## Ejecutar la actividad

```powershell
python -m scrapy crawl citas
```

Guardar todos los resultados en JSON (sobrescribe el archivo si ya existe):

```powershell
python -m scrapy crawl citas -O resultados_citas.json
```

La araña consulta `https://quotes.toscrape.com/`, extrae cita y autor, y sigue el enlace a las páginas siguientes. Hace falta conexión a Internet. Se respeta `robots.txt`, se usa una pausa y se limita a una solicitud simultánea por dominio.

## Construirla paso a paso en vivo

Abrí `citas_scrapy/spiders/citas_spider.py` y seguí las secciones del cuaderno `../Actividad_Scrapy_en_vivo.ipynb`:

1. Definí `name`, `start_urls` y `parse`.
2. Seleccioná las tarjetas con `response.css("div.quote")`.
3. Extraé `cita` y `autor` con `yield`.
4. Seguí el enlace `li.next` con `response.follow`.
5. Ejecutá el comando de exportación a JSON.

El proyecto está en su estado final como referencia. La solución original en inglés dentro de `../Activity_ScrapingwebquoteswithScrapy_SOLUTION/scrapy_demo_final` no se modifica.
