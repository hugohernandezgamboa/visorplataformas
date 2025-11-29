import re

def clean_column_name(name):
    """Corrige nombres automáticos"""
    name = name.replace("_", " ").title()
    return name

def get_readable_columns(columns):
    """Quita campos técnicos y genera etiquetas limpias"""
    excl = ["lat", "lon", "long", "geometry", "id"]

    keep = []
    labels = {}

    for c in columns:
        if not any(x in c.lower() for x in excl):
            keep.append(c)
            labels[c] = clean_column_name(c)

    return keep, labels

def format_value(val):
    """Formateo institucional"""
    try:
        return f"{val:,.0f}"
    except:
        return val
