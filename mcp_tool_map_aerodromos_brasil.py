
from mcp import tool
import requests
import geopandas as gpd
import geojson
import folium
from folium.plugins import FastMarkerCluster
import tempfile
from geobr import read_state

@tool(name="map_aerodromos_brasil", description="Gera um mapa interativo com dados dos aeródromos civis públicos do Brasil a partir de serviço WFS da ANAC.")
def map_aerodromos_brasil() -> str:
    url = "https://geoservicos.inde.gov.br/geoserver/MInfra/wfs"
    params = dict(
        service="WFS",
        version="1.3.0",
        request="GetFeature",
        typeName="MInfra:Aeródromos civis públicos",
        outputFormat="json",
    )
    r = requests.get(url, params=params)
    data = gpd.GeoDataFrame.from_features(geojson.loads(r.content), crs="EPSG:4674")
    
    data['centroid'] = data['geometry'].centroid
    data['latitude'] = data['centroid'].y
    data['longitude'] = data['centroid'].x

    lat_media = data['latitude'].mean()
    long_media = data['longitude'].mean()
    mapa = folium.Map(location=[lat_media, long_media], zoom_start=4, tiles='cartodbpositron')

    limites = folium.GeoJson(read_state().to_json(), style_function=lambda f: {
        'color': 'black', 'weight': 2, 'fillOpacity': 0.0
    })
    mapa.add_child(limites)

    cluster = FastMarkerCluster(name="Aeródromos")
    for _, row in data.iterrows():
        popup = f"<strong>Nome:</strong> {row.get('nome', '')}<br><strong>Município:</strong> {row.get('municipio', '')}<br><strong>UF:</strong> {row.get('uf', '')}<br><strong>Altitude:</strong> {row.get('altitude', '')}"
        folium.Marker(
            location=[row['latitude'], row['longitude']],
            popup=popup
        ).add_to(cluster)
    mapa.add_child(cluster)

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
    mapa.save(temp.name)
    return f"Mapa gerado: {temp.name}"
