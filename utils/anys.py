from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D

from utils.style import style_autor, style_verse

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"
onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats\figures"
def get_timeline(df):
    global ax, i
    df['naixement'] = pd.to_numeric(df['naixement'], errors='coerce')
    # Els autors vius s'omplen amb 2029 segons la versió actual
    df['defunció'] = pd.to_numeric(df['defunció'], errors='coerce').fillna(2029)
    # Converteix anys de publicació a numèric
    df['any'] = pd.to_numeric(df.get('any'), errors='coerce')

    df_autors = df.groupby('autor').agg({'naixement': 'min', 'defunció': 'max'}).reset_index()

    # Ordena per naixement
    df_autors = df_autors.sort_values('naixement').reset_index(drop=True)

    # Detecta possible columna que identifica cada obra (si existeix)
    possible_work_cols = ['obra', 'titol', 'título', 'titulo', 'title', 'work']
    work_col = next((c for c in possible_work_cols if c in df.columns), None)

    # Si hi ha una columna d'obra, comptem quantes rows té cada obra (per autor, any, obra)
    # Si no n'hi ha, fem el càlcul a partir de les rows per (autor, any) (cada row = línia/vers)
    if work_col is not None:
        # nombre de files per obra (suposant que cada fila és una unitat que volem comptar)
        rows_per_work = (
            df.dropna(subset=['any'])
              .groupby(['autor', 'any', work_col])
              .size()
              .reset_index(name='n_rows')
        )
        # sumem les files de totes les obres d'un mateix autor i any (un marcador per autor-any)
        rows_per_year = (
            rows_per_work.groupby(['autor', 'any'])['n_rows']
                         .sum()
                         .reset_index(name='n_rows')
        )
    else:
        # fallback: compta les files per (autor, any)
        rows_per_year = (
            df.dropna(subset=['any'])
              .groupby(['autor', 'any'])
              .size()
              .reset_index(name='n_rows')
        )

    # Converteix a dict autor -> {any: n_rows}
    counts_dict = {}
    for _, r in rows_per_year.iterrows():
        counts_dict.setdefault(r['autor'], {})[int(r['any'])] = float(r['n_rows'])

    # Diccionari autor -> llista d'anys de publicació (com ints) ordenada
    pubs = (
        df.dropna(subset=['any'])
          .assign(any=lambda d: d['any'].astype(int))
          .groupby('autor')['any']
          .apply(lambda s: sorted(s.tolist()))
          .to_dict()
    )

    # Prepara escala de mides: mapatge de nombre_de_files -> mida matplotlib (s: area en pts^2)
    MIN_MARKER = 30    # mida mínima (pts^2)
    MAX_MARKER = 300   # mida màxima (pts^2)
    # Troba el màxim global per normalitzar
    max_count = rows_per_year['n_rows'].max() if not rows_per_year.empty else 0.0
    if max_count <= 0:
        max_count = 1.0  # evita divisió per zero

    # Opció d'escala: 'linear' o 'sqrt' (ús sqrt per reduir l'impacte d'outliers)
    scale = 'linear'  # canvia a 'sqrt' si ho prefereixes

    # Paràmetres visuals per punts i barres (fàcils d'ajustar)
    POINT_COLOR = 'rosybrown'
    POINT_ALPHA = 0.6     # transparència dels punts (perquè es vegin "de fons")
    POINT_EDGE = 'black'    # evitar contorns negres que generen halos
    POINT_MARKER = 'd'
    BAR_ALPHA = 0.9        # lleugera transparència de les barres per deixar veure punts per sota

    fig, ax = plt.subplots(figsize=(12, max(0, 0.25 * len(df_autors))))

    y = np.arange(len(df_autors))
    # Marca com a "vius" aquells amb defunció == 2029 per color
    colors = np.where(df_autors['defunció'] == 2029, 'skyblue', 'lightcoral')

    # Dibuixem les barres amb un zorder major (per quedar per sobre dels punts)
    ax.barh(
        y,
        df_autors['defunció'] - df_autors['naixement'],
        left=df_autors['naixement'],
        color=colors,
        alpha=BAR_ALPHA,
        edgecolor='black',
        zorder=3
    )

    ax.set_yticks(y)
    ax.set_yticklabels([''] * len(df_autors))  # Elimina etiquetes de l'eix Y
    ax.set_xlabel('dècades')

    # Guardarem els text objects dels noms (no tornarem a moure'ls segons la instrucció)
    # (hem oblidat la "passa 2": no fem el reubicament automàtic del nom)
    # Nota: els punts es dibuixaran per sota de les barres (zorder menor) i amb transparència

    # Marca anys de naixement i defunció a cada barra, posa el nom dins la barra
    for i, row in df_autors.iterrows():
        # Any de naixement a l'esquerra
        ax.text(
            row['naixement'] - 1, y[i], int(row['naixement']),
            ha='right', va='center', fontsize=10,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='black'),
            zorder=5
        )
        # Si l'autor està marcat com a viu (defunció == 2029) no posem etiqueta al costat dret
        if int(row['defunció']) != 2029:
            label = f"{int(row['defunció'])}"
            ax.text(
                row['defunció'] + 1, y[i], label,
                ha='left', va='center', fontsize=10,
                bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='black'),
                zorder=5
            )

        # Nom de l'autor dins la barra (centrat; no es mourem encara)
        mid_x = row['naixement'] + (row['defunció'] - row['naixement']) / 2
        ax.text(
            mid_x, y[i], row['autor'],
            ha='center', va='center',
            fontsize=8, color='black', fontweight='bold',
            clip_on=True, zorder=6
        )

    # ARA: dibuixem tots els punts per les obres (per sota de les barres)
    # (jo també podria dibuixar-los per autor dins el bucle anterior; aquí ho faig separant lògica)
    for i, row in df_autors.iterrows():
        years = pubs.get(row['autor'], [])
        if len(years) == 0:
            continue

        # Calcula mida per cada any segons counts_dict
        sizes = []
        for yr in years:
            cnt = counts_dict.get(row['autor'], {}).get(int(yr), 0.0)
            if scale == 'sqrt':
                val = np.sqrt(cnt)
                max_val = np.sqrt(max_count)
            else:  # linear
                val = cnt
                max_val = max_count
            # normalitza entre MIN_MARKER i MAX_MARKER
            s = MIN_MARKER + (val / max_val) * (MAX_MARKER - MIN_MARKER)
            sizes.append(s)

        # Si hi ha molts punts, els distribuïm lleugerament en y per evitar solapaments
        if len(years) == 1:
            y_pos = np.array([y[i]])
        else:
            offsets = np.linspace(-0.12, 0.12, len(years))
            y_pos = y[i] + offsets

        # Dibuixem els punts AMB zorder inferior a les barres perquè quedin "de fons"
        ax.scatter(
            years, y_pos,
            marker=POINT_MARKER, c=POINT_COLOR, edgecolors=POINT_EDGE,
            s=sizes,
            alpha=POINT_ALPHA,
            linewidths=0.05,
            zorder=1,         # per sota de les barres (les barres tenen zorder=3)
            clip_on=False
        )

    # Calcula el rang de dècades i assegura que l'eix X acabi el 2029
    min_decada = int(df_autors['naixement'].min() // 10 * 10)
    max_value = max(df_autors['defunció'].max(), 2029)
    max_decada = int(max_value // 10 * 10)
    decades = np.arange(min_decada, max_decada + 1, 10)

    # Aplica etiquetes de dècada a l'eix X
    ax.set_xticks(decades)
    ax.set_xticklabels(decades, fontsize=10)

    # Grid vertical a cada dècada
    ax.grid(axis='x', linestyle='--', color='black')

    legend_elements = [
        # Barres per autors vius/morts
        plt.Rectangle((0, 0), 1, 1, facecolor='skyblue', alpha=BAR_ALPHA, label='Autor viu', edgecolor='black'),
        plt.Rectangle((0, 0), 1, 1, facecolor='lightcoral', alpha=BAR_ALPHA, label='Autor difunt', edgecolor='black'),
        # Punt d'exemple per obres publicades
        Line2D([0], [0], marker=POINT_MARKER, color='w', markerfacecolor=POINT_COLOR,
               label='Obra publicada', markersize=8, markeredgecolor=POINT_EDGE),
        # Punts d'exemple per escala de versos
        Line2D([0], [0], marker=POINT_MARKER, color='w', markerfacecolor=POINT_COLOR,
               label='> 100 versos', markersize=6, markeredgecolor=POINT_EDGE),
        Line2D([0], [0], marker=POINT_MARKER, color='w', markerfacecolor=POINT_COLOR,
               label='< 500 versos', markersize=10, markeredgecolor=POINT_EDGE),
        Line2D([0], [0], marker=POINT_MARKER, color='w', markerfacecolor=POINT_COLOR,
               label='> 500 versos', markersize=14, markeredgecolor=POINT_EDGE)
    ]

    # Afegim la llegenda
    ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(0.01, 0.99),
              fontsize=10, framealpha=1)

    ax.set_ylim(-0.5, len(df_autors) - 0.5)
    # Forcem el límit dret de l'eix X a 2029 (amb un petit marge)
    ax.set_xlim(df_autors['naixement'].min() - 12, 2029)
    ax.grid(axis='y', linestyle='--', color='black')
    plt.tight_layout()
    #plt.savefig('gràfics/línia_temps.png', dpi=600)
    plt.savefig(f'{onepath}/corpus/línia_temps.png', dpi=600)
    plt.show()



def get_any_publicacio(df):
    # Primer dataset: versos per dècada
    any_publicacio = df.groupby('any')['autor'].count().sort_index(ascending=True)
    # No need for ast.literal_eval since 'any' column is already processed as numeric
    any_publicacio.index = any_publicacio.index.map(lambda x: int(float(x)) - int(float(x)) % 10)
    any_publicacio = any_publicacio.groupby(any_publicacio.index).sum()
    total_versos = any_publicacio.sum()
    
    # Segon dataset: autors únics per dècada
    autors_any_publicacio = df.groupby('any')['autor'].nunique().sort_index(ascending=True)
    # No need for ast.literal_eval since 'any' column is already processed as numeric
    autors_any_publicacio.index = autors_any_publicacio.index.map(lambda x: int(float(x)) - int(float(x)) % 10)
    autors_any_publicacio = autors_any_publicacio.groupby(autors_any_publicacio.index).sum()
    # Reordena segons l'ordre del primer gràfic
    autors_any_publicacio = autors_any_publicacio.reindex(any_publicacio.index)
    total_autors = autors_any_publicacio.sum()

    decades_df = pd.DataFrame({
        'versos': any_publicacio,
        'autors': autors_any_publicacio
    })

    # Subplots un davall l'altre
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    
    # Versos per dècada
    max_v = any_publicacio.max()
    any_publicacio.plot(kind='bar', ax=ax1, **style_verse, xlabel='', ylabel='versos', legend=False)
    ax1.set_ylim(0, max_v * 1.13)
    for i, (a, v) in enumerate(any_publicacio.items()):
        percentatge = (v / total_versos) * 100
        ax1.text(i, v + max_v * 0.015, f'{percentatge:.2f}%', ha='center', va='bottom', fontsize=10, color='black')
    ax1.set_title("A", fontweight='bold')
    ax1.set_xticklabels(any_publicacio.index, rotation=45)
    ax1.set_xlabel('')
    
    # Autors únics per dècada
    max_v2 = autors_any_publicacio.max()
    autors_any_publicacio.plot(kind='bar', ax=ax2, **style_autor, xlabel='dècades de publicació', ylabel='autors', legend=False)
    ax2.set_ylim(0, max_v2 * 1.13)
    for i, (a, v) in enumerate(autors_any_publicacio.items()):
        percentatge = (v / total_autors) * 100
        ax2.text(i, v + max_v2 * 0.015, f'{percentatge:.2f}%', ha='center', va='bottom', fontsize=10, color='black')
    ax2.set_title("B", fontweight='bold')
    ax2.set_xticklabels(autors_any_publicacio.index, rotation=45)
    
    plt.tight_layout()
    #plt.savefig('gràfics/decades_publicacio.png', dpi=600)
    plt.savefig(f'{onepath}/corpus/decades_publicacio.png', dpi=600)
    plt.show()

    return decades_df
    
    