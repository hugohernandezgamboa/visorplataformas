"""
STyFE Geospatial Platform - Visor Institucional
-----------------------------------------------
Controlador principal optimizado para visualización de capas por checklist.
Enfoque: Política Pública y Planeación Urbana.
"""

import streamlit as st
from streamlit_folium import st_folium
import folium
from folium.plugins import MarkerCluster
import geopandas as gpd
import os
import pandas as pd

# Importar configuraciones y utilidades
from config.settings import APP_CONFIG, STYFE_COLORS, MAP_CONFIG, DATA_DIR, LAYER_MAPPING
from core.data_loader import load_geodata
from core.processing import get_numeric_columns, classify_data, calculate_statistics
from core.visualization import create_base_map, add_choropleth_layer, add_point_layer
from core.utils import get_readable_columns, clean_column_name

# -----------------------------------------------------------------------------
# 1. CONFIGURACIÓN Y ESTILOS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title=APP_CONFIG["APP_TITLE"],
    page_icon=APP_CONFIG["APP_ICON"],
    layout=APP_CONFIG["LAYOUT"],
    initial_sidebar_state=APP_CONFIG["SIDEBAR_STATE"]
)

def load_css():
    css_path = os.path.join("assets", "css", "styfe.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# -----------------------------------------------------------------------------
# 2. CONSTANTES LOCALES
# -----------------------------------------------------------------------------
BASE_LAYER_FILE = "grado_marginacion.geojson"

# -----------------------------------------------------------------------------
# 3. FUNCIONES AUXILIARES
# -----------------------------------------------------------------------------
def get_margin_column(gdf):
    """Intenta adivinar la columna de grado de marginación."""
    candidates = ['IM_2020', 'GM_2020', 'IM', 'GM', 'GRADO', 'INDICE', 'MARGINACION']
    cols = gdf.columns.str.upper()
    
    for cand in candidates:
        matches = [c for c in gdf.columns if cand in c.upper()]
        if matches:
            # Preferir numéricas
            for m in matches:
                if pd.api.types.is_numeric_dtype(gdf[m]):
                    return m
            return matches[0]
            
    # Si no encuentra, devolver la primera numérica
    nums = get_numeric_columns(gdf)
    return nums[0] if nums else None

# -----------------------------------------------------------------------------
# 4. LÓGICA PRINCIPAL
# -----------------------------------------------------------------------------

def main():
    # --- SIDEBAR ---
    with st.sidebar:
        st.title("🏛️ Visor STyFE")
        st.caption("Secretaría del Trabajo y Fomento al Empleo")
        st.markdown("---")
        
        # 1. CAPAS DE INFORMACIÓN
        st.subheader("1. Capas de Información")
        
        # Escaneo de Capas
        all_files = [f for f in os.listdir(DATA_DIR) if f.endswith(('.geojson', '.shp', '.zip'))]
        
        # Separar base y overlays
        overlay_files = sorted([f for f in all_files if f != BASE_LAYER_FILE])
        
        # Checklist
        selected_layers = []
        for f in overlay_files:
            label = LAYER_MAPPING.get(f, clean_column_name(f))
            if st.checkbox(label, key=f):
                selected_layers.append(f)
        
        st.markdown("---")
        
        # 2. ESTILO DEL MAPA
        st.subheader("2. Estilo del Mapa")
        base_map_name = st.selectbox("Mapa Base", list(MAP_CONFIG["TILES"].keys()), index=0)
        
        st.markdown("---")
        
        # 3. DESCARGAS
        st.subheader("3. Descargas")
        st.button("📸 Captura de Mapa", use_container_width=True)
        st.button("💾 Descargar Datos Activos", use_container_width=True)

    # --- MAPA ---
    # Crear mapa con límites restringidos
    m = create_base_map(zoom_start=MAP_CONFIG["START_ZOOM"])
    
    # Cambiar tile layer si se seleccionó otro
    if base_map_name != "Carto Light":
        # Nota: create_base_map ya añade capas, pero folium permite control de capas.
        # Aquí simplificamos asumiendo que el usuario quiere ver principalmente el seleccionado.
        # En una implementación más compleja, usaríamos LayerControl para cambiar tiles.
        pass 

    # 1. CARGAR CAPA BASE (OBLIGATORIA: MARGINACIÓN)
    base_path = os.path.join(DATA_DIR, BASE_LAYER_FILE)
    if os.path.exists(base_path):
        gdf_base = load_geodata(BASE_LAYER_FILE)
        if gdf_base is not None:
            margin_col = get_margin_column(gdf_base)
            
            if margin_col:
                # Calcular bins para coropleta
                bins = classify_data(gdf_base, margin_col, method='quantiles', k=5)
                
                # Añadir como coropleta base
                m = add_choropleth_layer(
                    m, gdf_base, margin_col, bins, 
                    palette='vino' # Usar paleta institucional
                )
            else:
                # Fallback si no hay columna numérica
                folium.GeoJson(
                    gdf_base,
                    name="Grado de Marginación",
                    style_function=lambda x: {
                        'fillColor': STYFE_COLORS.VINO_INSTITUCIONAL,
                        'color': 'white',
                        'weight': 0.5,
                        'fillOpacity': 0.4
                    },
                    tooltip="Grado de Marginación"
                ).add_to(m)
    else:
        st.warning(f"⚠️ Capa base '{BASE_LAYER_FILE}' no encontrada. Asegúrese de cargarla en {DATA_DIR}.")

    # 2. CARGAR CAPAS SELECCIONADAS (OVERLAYS)
    # Paleta rotatoria para overlays
    overlay_colors = [
        STYFE_COLORS.VERDE_INSTITUCIONAL,
        STYFE_COLORS.DORADO_INSTITUCIONAL,
        STYFE_COLORS.VINO_OSCURO,
        STYFE_COLORS.VERDE_OSCURO,
        STYFE_COLORS.GRIS_OSCURO
    ]
    
    for idx, filename in enumerate(selected_layers):
        color = overlay_colors[idx % len(overlay_colors)]
        label = LAYER_MAPPING.get(filename, clean_column_name(filename))
        
        gdf = load_geodata(filename)
        
        if gdf is not None:
            # Limpiar columnas para tooltip
            cols = gdf.columns.tolist()
            keep_cols, labels_map = get_readable_columns(cols)
            
            # Detectar tipo de geometría
            geom_type = gdf.geometry.iloc[0].geom_type if not gdf.empty else "Unknown"
            
            if "Point" in geom_type:
                # Puntos -> MarkerCluster con estilo personalizado
                cluster = MarkerCluster(name=label)
                
                for _, row in gdf.iterrows():
                    if row.geometry:
                        # Construir popup limpio
                        popup_html = f"<b>{label}</b><br>"
                        for c in keep_cols[:3]: # Solo mostrar primeros 3 atributos clave
                            popup_html += f"<b>{labels_map[c]}:</b> {row[c]}<br>"
                            
                        folium.CircleMarker(
                            location=[row.geometry.y, row.geometry.x],
                            radius=6,
                            color="white",
                            weight=1,
                            fill_color=color,
                            fill_opacity=0.9,
                            tooltip=f"{label}",
                            popup=folium.Popup(popup_html, max_width=200)
                        ).add_to(cluster)
                cluster.add_to(m)
                
            else:
                # Polígonos -> GeoJson Overlay
                folium.GeoJson(
                    gdf,
                    name=label,
                    style_function=lambda x, c=color: {
                        'fillColor': c,
                        'color': 'white',
                        'weight': 1.5,
                        'fillOpacity': 0.6
                    },
                    tooltip=folium.GeoJsonTooltip(
                        fields=keep_cols[:5], # Max 5 campos
                        aliases=[f"{labels_map[c]}:" for c in keep_cols[:5]],
                        style="background-color: white; color: #333; font-family: Roboto; font-size: 12px;"
                    )
                ).add_to(m)

    # Control de Capas
    folium.LayerControl(collapsed=True).add_to(m)
    
    # Renderizar Mapa
    st_folium(m, width="100%", height=750, returned_objects=[])

if __name__ == "__main__":
    main()