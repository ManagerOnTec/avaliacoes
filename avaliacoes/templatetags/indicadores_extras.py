# app avaliacoes, pasta templatetags criada manualmente
from django import template

register = template.Library()

# filtro personalizado para divisão


@register.filter
def div(value, arg):
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return 0
