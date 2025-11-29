# ---------------------------------------------------
# CONFIGURACIÓN GENERAL DE LA PLATAFORMA STyFE
# ---------------------------------------------------

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# -------------------------
# CONFIGURACIÓN DE LA APP
# -------------------------
APP_CONFIG = {
    "APP_TITLE": "Plataforma de Análisis Territorial - STyFE",
    "APP_ICON": "🏛️",
    "LAYOUT": "wide",
    "SIDEBAR_STATE": "expanded"
}

# -------------------------
# COLORES INSTITUCIONALES
# -------------------------
class STYFE_COLORS:
    VINO_INSTITUCIONAL = "#9F2241"
    VERDE_INSTITUCIONAL = "#235B4E"
    DORADO_INSTITUCIONAL = "#BC955C"
    BEIGE_INSTITUCIONAL = "#DDC9A3"
    GRIS_OSCURO = "#6F7271"
    VINO_OSCURO = "#691C32"
    VERDE_OSCURO = "#10312B"

# -------------------------
# CONFIGURACIÓN DEL MAPA
# -------------------------
MAP_CONFIG = {
    "DEFAULT_LOCATION": [19.4326, -99.1332],  # Centro CDMX
    "DEFAULT_ZOOM": 10,
    "START_ZOOM": 10,
    "TILES": {
        "Carto Light": "CartoDB positron",
        "OpenStreetMap": "OpenStreetMap"
    }
}

# -------------------------
# DICCIONARIO INSTITUCIONAL DE CAPAS
# -------------------------
LAYER_MAPPING = {
    "carpetas.geojson": "Carpetas de Investigación",
    "ut.geojson": "Unidades Territoriales (UT)",
    "pilares.geojson": "PILARES",
    "utopias.geojson": "UTOPÍAS",
    "bicicestacionamientos.geojson": "Biciestacionamientos",
    "estacionamientos_moto.geojson": "Estacionamientos para Moto",
    "centros_justicia.geojson": "Centros de Justicia",
    "grado_marginacion.geojson": "Grado de Marginación (Base)"
}
