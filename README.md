# Tablas Extremas

Sitio Django de venta de tablas de **Skate, Surf y Snowboard**. Cada tabla muestra marca, talla,
origen (nacional o importada), precio y modalidad (por ejemplo Street o Vertical en skate).
Los datos están en un archivo JSON.

## Cómo ejecutarlo

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python manage.py runserver
```
Abrir http://127.0.0.1:8000/

## Cumplimiento de la evaluación

| Condición | Dónde está |
|---|---|
| Proyecto Django con app propia | App `catalogo` en `INSTALLED_APPS`; rutas en `catalogo/urls.py` (con `include` en `config/urls.py`); templates en `catalogo/templates/`, estáticos en `catalogo/static/` |
| Al menos 4 páginas | Inicio, Catálogo, Detalle, Estadísticas, Nosotros y Carrito (vista + URL + template cada una). Todas extienden `base.html`, con menú usando `{% url %}` |
| Datos en JSON | `catalogo/data/tablas.json`: 12 registros, 11 campos (texto y números). Leído con `json.load` en `views.py` (`cargar_tablas`) y mostrado con `{% for %}` |
| Lógica en Python y template | Vistas `catalogo` y `estadisticas`: contadores, sumas, promedios y filtros con `for`/`if`. Templates: `{% if %}` para stock (agotado / últimas unidades / en stock) y origen |
| Paquete externo | **Babel** (`requirements.txt`), usado en `catalogo/templatetags/formato.py` para dar formato de pesos chilenos |
| Front end con IA y registro | Bootstrap 5 + CSS/JS propio; ver sección «Uso de IA» |

## Estructura

```
config/                 configuración del proyecto
catalogo/
  data/tablas.json      datos
  views.py  urls.py  carrito.py  context_processors.py
  templatetags/formato.py
  templates/catalogo/   base.html + páginas
  static/catalogo/      css/ y js/
```