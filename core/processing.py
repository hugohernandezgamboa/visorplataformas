import numpy as np
import pandas as pd

def get_numeric_columns(gdf):
    """Devuelve columnas numéricas válidas"""
    return gdf.select_dtypes(include=[np.number]).columns.tolist()

def classify_data(gdf, column, method="quantiles", k=5):
    """Clasificación para coropletas"""
    s = gdf[column].replace([np.inf, -np.inf], np.nan).dropna()

    if method == "quantiles":
        bins = np.quantile(s, np.linspace(0, 1, k + 1))
    else:
        bins = np.linspace(s.min(), s.max(), k + 1)

    return bins

def calculate_statistics(gdf, column):
    """Estadística básica"""
    return {
        "mín": float(gdf[column].min()),
        "máx": float(gdf[column].max()),
        "media": float(gdf[column].mean()),
        "total": float(gdf[column].sum())
    }
