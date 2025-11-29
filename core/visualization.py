import folium
import branca.colormap as cm
from config.settings import STYFE_COLORS, MAP_CONFIG

def create_base_map(zoom_start=10):
    """Mapa institucional con límites a CDMX"""
    m = folium.Map(
        location=MAP_CONFIG["DEFAULT_LOCATION"],
        zoom_start=zoom_start,
        tiles=MAP_CONFIG["TILES"]["Carto Light"],
        control_scale=True,
        prefer_canvas=True,
        max_bounds=True
    )

    # Limitar extensión a ZMVM
    bounds = [[18.9, -99.6], [19.8, -98.8]]
    m.fit_bounds(bounds)

    return m

def add_choropleth_layer(m, gdf, column, bins, palette="vino"):
    """Capa base categorizada de marginación"""

    if palette == "vino":
        colormap = cm.linear.OrRd_05.scale(bins.min(), bins.max())
    else:
        colormap = cm.linear.Blues_05.scale(bins.min(), bins.max())

    folium.GeoJson(
        gdf,
        name="Grado de Marginación",
        style_function=lambda f: {
            "fillColor": colormap(f["properties"][column]),
            "color": "white",
            "weight": 0.5,
            "fillOpacity": 0.7,
        }
    ).add_to(m)

    colormap.caption = f"{column}"
    colormap.add_to(m)

    return m

def add_point_layer(m, gdf, label, color):
    """Capa optimizada de puntos"""
    for _, row in gdf.iterrows():
        if row.geometry:
            folium.CircleMarker(
                location=[row.geometry.y, row.geometry.x],
                radius=6,
                color="white",
                weight=1,
                fill_color=color,
                fill_opacity=0.9,
                tooltip=label
            ).add_to(m)

    return m
