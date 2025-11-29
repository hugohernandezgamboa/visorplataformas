import geopandas as gpd
from pathlib import Path

# Ruta al shapefile original
ruta_original = Path(r"C:\Users\h_maq\OneDrive\Desktop\Mapa Montse\Shapes\GradoMarginación.shp")

# Leer shapefile
gdf = gpd.read_file(ruta_original)
print("CRS original:", gdf.crs)

# Si el CRS no está definido, asignamos el correcto (México ITRF 2008 LCC)
if gdf.crs is None:
    gdf.set_crs("EPSG:6372", inplace=True)  # México Lambert Conformal Conic ITRF2008

# Convertir correctamente a EPSG:4326
try:
    gdf_4326 = gdf.to_crs(epsg=4326)
    print("✅ Convertido correctamente a EPSG:4326 (lat/lon)")
except Exception as e:
    print("❌ Error al convertir:", e)
    exit()

# Verificar rango de coordenadas
xmin, ymin, xmax, ymax = gdf_4326.total_bounds
print(f"Rango coordenadas: {xmin}, {ymin}, {xmax}, {ymax}")

# Guardar el GeoJSON corregido
salida = ruta_original.parent / "grado_marginacion_CORREGIDO.geojson"
gdf_4326.to_file(salida, driver="GeoJSON", encoding="utf-8")
print("Archivo guardado en:", salida)
