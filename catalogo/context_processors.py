from .carrito import Carrito


def carrito_info(request):
    """Cantidad de productos del carrito, disponible en todos los templates (menú)."""
    return {'carrito_cantidad': len(Carrito(request))}
