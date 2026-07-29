from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Accede a dictionary[key] desde templates Django."""
    return dictionary.get(key)
