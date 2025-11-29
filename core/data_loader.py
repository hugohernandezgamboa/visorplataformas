import geopandas as gpd
from pathlib import Path
from config.settings import DATA_DIR

def load_geodata(filename):
    """Carga segura de archivos GeoJSON o SHP"""
    try:
        path = Path(DATA_DIR) / filename
        gdf = gpd.read_file(path)

        if gdf.crs is None:
            gdf = gdf.set_crs(epsg=4326)
        else:
            gdf = gdf.to_crs(epsg=4326)

        return gdf

    except Exception as e:
        print(f"❌ Error al cargar {filename}: {e}")
        return None
