from pathlib import Path

import contextily as ctx
import folium
import geopandas
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from opencage.geocoder import OpenCageGeocode

from resultats_.utils.scale_plots import set_size
width = 418.25368

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 11})
plt.rcParams["svg.fonttype"] = "none"

mpl.rcParams["xtick.color"] = "black"      # color de ticks (opcional però recomanat)
mpl.rcParams["ytick.color"] = "black"
mpl.rcParams["xtick.labelcolor"] = "black" # color de les etiquetes dels ticks (opcional)
mpl.rcParams["ytick.labelcolor"] = "black"

mpl.rcParams["axes.spines.left"] = True
#mpl.rcParams["axes.spines.right"] = True
mpl.rcParams["axes.spines.bottom"] = True
#mpl.rcParams["axes.spines.top"] = True
mpl.rcParams["axes.edgecolor"] = "black"
mpl.rcParams["axes.linewidth"] = 0.45
mpl.rcParams['patch.linewidth'] = 0.4
# opcional:
# mpl.rcParams['axes.linewidth'] = 0.6

onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats\figures"
def get_city(ciutat):
    API_KEY = '01581e003d46405288a924359af3c5a8'

    # Inicialitza el geocodificador
    geocoder = OpenCageGeocode(API_KEY)

    # Prepara un diccionari per a les dades
    dades = {'ciutat': [], 'latitud': [], 'longitud': [], 'província': [], 'país': []}

    # Obté les coordenades per a cada ciutat
    if ciutat != 'Selva':
        resultat = geocoder.geocode(ciutat, continent='Europe', no_annotations='1')
        if resultat:
            for x in range(0, len(resultat)):
                if resultat[x]['components']['continent'] == 'Europe':
                    coordenades = resultat[x]['geometry']
                    dades['ciutat'].append(ciutat)
                    dades['latitud'].append(coordenades['lat'])
                    dades['longitud'].append(coordenades['lng'])
                    components = resultat[x]['components']
                    provincia = components.get('state', 'Desconeguda')
                    pais = components.get('country', 'Desconegut')
                    dades['província'].append(provincia)
                    dades['país'].append(pais)
                    # print(f"{ciutat}: {coordenades['lat']}, {coordenades['lng']}")
        return dades['latitud'][0], dades['longitud'][0], dades['província'][0], dades['país'][0]
    else:
        resultat = geocoder.geocode('Selva, Balearic Islands, Spain', country='Spain', state_code='IB',
                                    no_annotations='1')
        if resultat:
            for x in range(0, len(resultat)):
                if resultat[x]['components']['continent'] == 'Europe':
                    coordenades = resultat[x]['geometry']
                    dades['ciutat'].append(ciutat)
                    dades['latitud'].append(coordenades['lat'])
                    dades['longitud'].append(coordenades['lng'])
                    components = resultat[x]['components']
                    provincia = components.get('state', 'Desconeguda')
                    pais = components.get('country', 'Desconegut')
                    dades['província'].append(provincia)
                    dades['país'].append(pais)
                    # print(f"{ciutat}: {coordenades['lat']}, {coordenades['lng']}")
        return dades['latitud'][0], dades['longitud'][0], dades['província'][0], dades['país'][0]


def genera_geodades(data_set, path='mapa.json'):
    # Agrupa per ciutat i compta el nombre de poetes per ciutat
    cities_df = data_set.groupby('ciutat').size().reset_index(name='count')

    # Afegeix les coordenades de cada ciutat amb get_city(city)
    coords = cities_df['ciutat'].apply(lambda x: get_city(x))

    # El dataframe ha de tenir les columnes ['ciutat', 'poetes', 'latitud', 'longitud', 'noms_poetes']
    cities_df['ciutat'] = cities_df['ciutat']
    cities_df['poetes'] = cities_df['count']
    cities_df['latitud'] = coords.apply(lambda x: x[0])
    cities_df['longitud'] = coords.apply(lambda x: x[1])
    cities_df['província'] = coords.apply(lambda x: x[2])
    cities_df['país'] = coords.apply(lambda x: x[3])
    cities_df['versos'] = data_set.groupby('ciutat')['1'].count().values
    cities_df['noms_poetes'] = data_set.groupby('ciutat')['autor'].nunique().values

    # Calcula el percentatge de poetes i versos per ciutat
    cities_df['poetes_rel'] = (cities_df['poetes'] / cities_df['poetes'].sum()) * 100
    cities_df['versos_rel'] = (cities_df['versos'] / cities_df['versos'].sum()) * 100

    # Genera un  mapa  amb les coordenades de les ciutats
    mapa = folium.Map(location=[39.5, 2.5], zoom_start=6)  # Centrat als Països Catalans
    autors = folium.FeatureGroup("Autors")
    versos = folium.FeatureGroup("Versos")

    # Afegir punts al mapa
    for index, row in cities_df.iterrows():
        folium.CircleMarker(
            location=(row['latitud'], row['longitud']),
            radius=row['poetes'] * 0.5,  # Escala proporcional al nombre de poetes
            popup=folium.Popup(
                f"<b>{row['ciutat']}</b><br>"
                f"Poetes: {row['poetes']}<br>"
                f"Noms: {row['noms_poetes']}",
                max_width=300  # Amplada màxima del popup
            ),
            color="blue",
            fill=True,
            fill_color="blue"
        ).add_to(autors)

        folium.CircleMarker(
            location=(row['latitud'], row['longitud']),
            radius=row['versos'] * 0.001,  # Escala proporcional al nombre de versos
            popup=folium.Popup(
                f"<b>{row['ciutat']}</b><br>"
                f"Versos: {row['versos']}<br>",
                max_width=300  # Amplada màxima del popup
            ),
            color="red",
            fill=True,
            fill_color="red"
        ).add_to(versos)

    mapa.add_child(autors)
    mapa.add_child(versos)

    folium.LayerControl().add_to(mapa)
    gdf = geopandas.GeoDataFrame(cities_df, geometry=geopandas.points_from_xy(cities_df.longitud, cities_df.latitud))
    gdf.crs = "EPSG:4326"  # Defineix el sistema de coordenades
    # Desam el geodataframe com a geojson
    gdf.to_file(Path(path), driver='GeoJSON')

    return cities_df, gdf

def mapa(geojson, mode='dynamic'):
    # Converteix el sistema de coordenades a WGS84 (EPSG:4326)
    gdf = geojson.to_crs(epsg=4326)

    # =================== FIGURA A: MAPA PER AUTORS ===================
    fig1, ax1 = plt.subplots(figsize=set_size(width))  # menys alçada que abans

    gdf.plot(
        ax=ax1,
        marker='o',
        color='blue',
        markersize=gdf['poetes'] * 0.015,
        alpha=0.5,
        label="Autors"
    )
    ctx.add_basemap(
        ax1,
        crs=gdf.crs.to_string(),
        source=ctx.providers.CartoDB.PositronNoLabels,
        zoom=8
    )

    ax1.axis('off')

    plt.tight_layout()
    plt.savefig('../gràfics/DecaCo/mapa_autors.png', dpi=600, bbox_inches='tight')
    plt.savefig(f'{onepath}/corpus/mapa_autors.png', dpi=600, bbox_inches='tight')
    plt.show()
    plt.close(fig1)

    # =================== FIGURA B: MAPA PER VERSOS ===================
    fig2, ax2 = plt.subplots(figsize=set_size(width))  # menys alçada que abans

    gdf.plot(
        ax=ax2,
        marker='o',
        color='red',
        markersize=gdf['versos'] * 0.03,
        alpha=0.5,
        edgecolor='none',
        label="Versos"
    )
    ctx.add_basemap(
        ax2,
        crs=gdf.crs.to_string(),
        source=ctx.providers.CartoDB.PositronNoLabels,
        zoom=8
    )
    ax2.axis('off')

    plt.tight_layout()
    plt.savefig('../gràfics/DecaCo/mapa_versos.png', dpi=600, bbox_inches='tight')
    plt.savefig(f'{onepath}/corpus/mapa_versos.png', dpi=600, bbox_inches='tight')
    plt.show()
    plt.close(fig2)
def genera_mapa(data_set):
    # comprova si el mapa existeix
    if Path('mapa.json').is_file():
        mapa(geopandas.read_file('mapa.json'))
        return
    else:
        cities_df, gdf = genera_geodades(data_set, 'mapa.json')
        mapa(gdf)