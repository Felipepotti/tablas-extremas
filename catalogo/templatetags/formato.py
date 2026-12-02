from babel.numbers import format_currency  # paquete externo: Babel
from django import template

register = template.Library()


@register.filter
def clp(valor):
    """Formatea un número como pesos chilenos: 59990 -> $59.990"""
    try:
        return format_currency(valor, 'CLP', locale='es_CL')
    except (TypeError, ValueError):
        return valor
