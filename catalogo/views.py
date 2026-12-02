import json
from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .carrito import Carrito

RUTA_JSON = Path(__file__).resolve().parent / 'data' / 'tablas.json'

CATEGORIAS = {
    'skate': ('Skate', 'Tablas para calle, parque y rampa.'),
    'surf': ('Surf', 'Tablas para olas pequeñas y grandes.'),
    'snowboard': ('Snowboard', 'Tablas para parque, nieve polvo y montaña.'),
}


def cargar_tablas():
    """Lee el archivo JSON y devuelve la lista de tablas."""
    with open(RUTA_JSON, encoding='utf-8') as archivo:
        return json.load(archivo)


# ---------------- Página 1: Inicio ----------------
def inicio(request):
    tablas = cargar_tablas()
    categorias = []
    for slug, (nombre, descripcion) in CATEGORIAS.items():
        cantidad = 0
        for t in tablas:
            if t['categoria'] == nombre:
                cantidad += 1
        categorias.append({'slug': slug, 'nombre': nombre, 'descripcion': descripcion, 'cantidad': cantidad})

    mejores = sorted(tablas, key=lambda t: t['valoracion'], reverse=True)[:3]
    return render(request, 'catalogo/inicio.html', {'categorias': categorias, 'mejores': mejores})


# ---------------- Página 2: Catálogo con filtros ----------------
def catalogo(request):
    tablas = cargar_tablas()
    slug = request.GET.get('categoria', '')
    modalidad = request.GET.get('modalidad', '')
    origen = request.GET.get('origen', '')
    orden = request.GET.get('orden', '')

    categoria_nombre = CATEGORIAS[slug][0] if slug in CATEGORIAS else ''

    modalidades = []
    resultado = []
    suma = 0
    for t in tablas:
        if categoria_nombre and t['categoria'] != categoria_nombre:
            continue
        if t['modalidad'] not in modalidades:
            modalidades.append(t['modalidad'])
        if modalidad and t['modalidad'] != modalidad:
            continue
        if origen and t['origen'] != origen:
            continue
        resultado.append(t)
        suma += t['precio']

    if orden == 'precio':
        resultado.sort(key=lambda t: t['precio'])
    elif orden == '-precio':
        resultado.sort(key=lambda t: t['precio'], reverse=True)

    cantidad = len(resultado)
    promedio = round(suma / cantidad) if cantidad else 0

    return render(request, 'catalogo/catalogo.html', {
        'tablas': resultado, 'cantidad': cantidad, 'promedio': promedio,
        'modalidades': modalidades, 'categorias': CATEGORIAS,
        'f': {'categoria': slug, 'modalidad': modalidad, 'origen': origen, 'orden': orden},
        'titulo': categoria_nombre or 'Todas las tablas',
    })


# ---------------- Página 3: Detalle ----------------
def detalle(request, pk):
    tablas = cargar_tablas()
    tabla = None
    for t in tablas:
        if t['id'] == pk:
            tabla = t
    if tabla is None:
        raise Http404('Tabla no encontrada')

    relacionadas = []
    for t in tablas:
        if t['categoria'] == tabla['categoria'] and t['id'] != pk:
            relacionadas.append(t)
    return render(request, 'catalogo/detalle.html', {'t': tabla, 'relacionadas': relacionadas[:3]})


# ---------------- Página 4: Estadísticas ----------------
def estadisticas(request):
    tablas = cargar_tablas()
    por_categoria = {}
    nacionales = importadas = agotadas = 0
    valor_inventario = 0

    for t in tablas:
        c = por_categoria.setdefault(t['categoria'], {'cantidad': 0, 'suma': 0, 'stock': 0})
        c['cantidad'] += 1
        c['suma'] += t['precio']
        c['stock'] += t['stock']
        valor_inventario += t['precio'] * t['stock']
        if t['origen'] == 'Nacional':
            nacionales += 1
        else:
            importadas += 1
        if t['stock'] == 0:
            agotadas += 1

    resumen = []
    mayor = 0
    for nombre, c in por_categoria.items():
        promedio = round(c['suma'] / c['cantidad'])
        mayor = max(mayor, promedio)
        resumen.append({'categoria': nombre, 'cantidad': c['cantidad'], 'stock': c['stock'], 'promedio': promedio})
    for fila in resumen:
        fila['porcentaje'] = round(fila['promedio'] * 100 / mayor) if mayor else 0

    return render(request, 'catalogo/estadisticas.html', {
        'total': len(tablas), 'nacionales': nacionales, 'importadas': importadas, 'agotadas': agotadas,
        'valor_inventario': valor_inventario, 'resumen': resumen,
        'mas_cara': max(tablas, key=lambda t: t['precio']),
        'mas_barata': min(tablas, key=lambda t: t['precio']),
    })


# ---------------- Página 5: Nosotros ----------------
def nosotros(request):
    return render(request, 'catalogo/nosotros.html')


# ---------------- Página 6: Carrito ----------------
def ver_carrito(request):
    carrito = Carrito(request)
    por_id = {t['id']: t for t in cargar_tablas()}
    lineas = []
    total = 0
    for pid, cantidad in carrito.items.items():
        t = por_id.get(int(pid))
        if t:
            subtotal = t['precio'] * cantidad
            total += subtotal
            lineas.append({'tabla': t, 'cantidad': cantidad, 'subtotal': subtotal})

    texto = 'Hola! Quiero comprar:\n'
    for l in lineas:
        texto += f"- {l['cantidad']} x {l['tabla']['marca']} {l['tabla']['nombre']} ({l['tabla']['talla']}) = ${l['subtotal']}\n"
    texto += f'Total: ${total}'
    wa = f'https://wa.me/{settings.WHATSAPP_NUMBER}?text={quote(texto)}'
    return render(request, 'catalogo/carrito.html', {'lineas': lineas, 'total': total, 'wa': wa})


@require_POST
def agregar_al_carrito(request, pk):
    tabla = next((t for t in cargar_tablas() if t['id'] == pk), None)
    if tabla is None:
        raise Http404('Tabla no encontrada')
    if tabla['stock'] > 0:
        Carrito(request).agregar(pk, tabla['stock'])
        messages.success(request, f"«{tabla['nombre']}» agregada al carrito.")
    else:
        messages.error(request, 'Esa tabla está agotada.')
    return redirect('carrito')


@require_POST
def actualizar_carrito(request, pk):
    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except ValueError:
        cantidad = 1
    Carrito(request).actualizar(pk, cantidad)
    return redirect('carrito')


@require_POST
def quitar_del_carrito(request, pk):
    Carrito(request).quitar(pk)
    return redirect('carrito')


@require_POST
def vaciar_carrito(request):
    Carrito(request).vaciar()
    return redirect('carrito')
