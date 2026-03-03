import string
from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib import pyplot as plt, font_manager
from matplotlib.colors import to_hex
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from scipy.spatial.distance import pdist

from pathlib import Path
import matplotlib as mpl
from matplotlib import pyplot as plt, font_manager

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
#prop = font_manager.FontProperties(fname=fpath)
#plt.rcParams['font.family'] = 'sans-serif'
#plt.rcParams['font.sans-serif'] = prop.get_name()
#plt.rcParams.update({'font.size': 12})
tex_fonts = {
    # Use LaTeX to write all text
    "text.usetex": True,
    "font.family": "serif",
    # Use 10pt font in plots, to match 10pt font in document
    "axes.labelsize": 12,
    "font.size": 12,
    # Make the legend/label fonts a little smaller
    "legend.fontsize": 12,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12
}

plt.rcParams.update(tex_fonts)
#plt.rcParams["svg.fonttype"] = "none"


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
from utils.style import style_verse, style_autor

onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats"
from resultats_.utils.scale_plots import set_size
width = 418.25368

def dendrograma_stress(df, dataset, llindar, fig_ncols, mides, titol):
    """Fusiona dendrograma_matplotlib i dendrograma_stress en una sola funció optimitzada.

    Manté tota la funcionalitat prèvia:
    - calcula distàncies i linkage (ward) sobre `df`,
    - dibuixa el dendrograma (nodes "mixtes" en gris fosc, etiquetes en negre,
      una etiqueta especial en vermell si existeix),
    - desa PNG/SVG del dendrograma i un XLSX amb la matriu Z,
    - etiqueta autors amb clústers (coherent amb fcluster),
    - dibuixa subgràfics de línies (scatterplot+line) on cada línia és un autor del clúster,
      la mitjana del clúster és una línia vermella discontínua amb punts,
    - desa l'SVG dels clusters i imprimeix el peu de figura tal com estava.

    Aquesta versió optimitza:
    - evita recorreguts innecessaris i fa agrupacions via pandas per calcular mitjanes,
    - precomputació dels conjunts de fulles per node del linkage per fer link_color_func O(1) per node,
    - crea directoris si és necessari abans de desar arxius.

    Nota: Aquesta funció assumeix que hi ha a l'entorn les variables globals següents:
      - df: pd.DataFrame amb index = autors i columnes = síl·labes
      - df_stress_top: DataFrame original amb col. 'autor' usada per assignar clusters
      - sillabes: llista/array de noms de síl·labes (mateix ordre que les columnes de df)
      - getUSB(): funció que retorna el path base (string)
      - corpus: nom de corpus (string) usat per construir rutes
    Per compatibilitat amb el codi anterior, la funció exposa algunes variables com globals:
      dist, Z, df_stress, fig
    """

    # --- 1) Distància i linkage (ward) ---
    from resultats_.utils.scale_plots import set_size
    width = 418.25368
    onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats"
    dist = pdist(df.values, metric='euclidean')
    Z = linkage(dist, method='ward')

    # Nom de fitxer del dendrograma
    dendrograma_name = f'dendrograma_{titol}_{llindar}'

    # --- 2) Clusters coherents (fcluster) i mappings ràpids ---
    labels_arr = fcluster(Z, t=llindar, criterion='distance')
    n = df.shape[0]
    unique_clusters = sorted(set(labels_arr))
    n_clusters = len(unique_clusters)

    # mapping autor -> cluster (directe)
    autor_to_cluster = dict(zip(df.index.tolist(), labels_arr.tolist()))

    # colors: palette qualitativa (assegurem com a mínim 1 color)
    colors = sns.color_palette('tab10', n_colors=max(1, n_clusters))
    colors_hex = [to_hex(c) for c in colors]
    cluster_to_color = {cluster: colors_hex[i] for i, cluster in enumerate(unique_clusters)}

    # --- 3) Precomputació dels conjunts de fulles per cada node (optimitzat) ---
    Z_int = Z.astype(int)
    leaf_sets = {i: {i} for i in range(n)}
    for i, (l, r, *_rest) in enumerate(Z_int):
        node_id = n + i
        leaf_sets[node_id] = leaf_sets[l] | leaf_sets[r]

    mixed_color = "#333333"  # gris fosc per a nodes mixtes

    def link_color_func(node_id):
        # node_id és l'index de node que dendrogram passa aquí.
        leaves = leaf_sets.get(node_id, set())
        if not leaves:
            return mixed_color
        cluster_ids = set(labels_arr[list(leaves)])
        if len(cluster_ids) == 1:
            return cluster_to_color[next(iter(cluster_ids))]
        return mixed_color

    # --- 4) Dibuixam el dendrograma (integrat) ---
    fig_dend, ax = plt.subplots(figsize=mides)
    ddata = dendrogram(
        Z,
        orientation='left',
        labels=df.index.tolist(),
        ax=ax,
        leaf_font_size=10,
        color_threshold=llindar,
        link_color_func=link_color_func
    )

    # Etiquetes en negre, amb una etiqueta especial en vermell si existeix
    special_label = 'Prosa (mitjana)'
    special_color = '#FF0000'
    for text in ax.get_yticklabels():
        label_text = text.get_text()
        if (special_label is not None) and (label_text == special_label):
            text.set_color(special_color)
        else:
            text.set_color("#000000")

    # Estètica mínima i desa fitxers PNG/SVG
    ax.set_facecolor('white')
    for spine in ['top', 'right', 'left']:
        ax.spines[spine].set_visible(False)
    ax.tick_params(left=False, bottom=True, labelbottom=True, labelleft=False)
    plt.tight_layout()
    plt.grid(False)

    fig_dend.savefig(f'gràfics/dendrograma_{titol}_{llindar}.png', dpi=600)
    fig_dend.savefig(f'{onepath}/figures/externs/dendrograma_{titol}_{llindar}.png', dpi=600)
    plt.show()
    plt.close(fig_dend)

    # Desa matriu Z a xlsx
    pd.DataFrame(Z).to_excel(f'csv/dendrograma_{titol}_{llindar}.xlsx')

    # --- 5) Assignem clúster al dataframe original sense warnings ---
    df_stress = dataset.copy()
    # Map segur; si algun autor no està en autor_to_cluster, posa NaN
    df_stress['cluster'] = df_stress['autor'].map(autor_to_cluster)
    # Exposem els noms globals que el codi existent podia usar
    globals()['dist'] = dist
    globals()['Z'] = Z
    globals()['df_stress'] = df_stress

    # --- 6) Preparem les mitjanes per clúster (ràpid: groupby sobre df) ---
    # Creem una sèries de labels alineada amb df.index per agrupar
    cluster_series = pd.Series(labels_arr, index=df.index, name='cluster')
    cluster_means_df = df.groupby(cluster_series).mean()

    # Orden de clústers segons unique_clusters
    clusters = unique_clusters
    n_clusters = len(clusters)
    n_cols = fig_ncols
    n_rows = int(np.ceil(n_clusters / n_cols)) if n_clusters > 0 else 1
    alphabet = list(string.ascii_uppercase)

    # Creem figura amb la mida desitjada
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(4 * n_cols, 2.5 * n_rows))
    # Normalitzem axes a array pla
    if isinstance(axes, np.ndarray):
        axes = axes.flatten()
    else:
        axes = np.array([axes])

    # Espai vertical per llegibilitat
    vertical_spacing = 0.6
    fig.subplots_adjust(hspace=vertical_spacing)

    sillabes = [str(x) for x in range(1, 11)]
    x = np.arange(len(sillabes))  # coordenades x numèriques per a plot

    # Prepara author_means_df (cada autor ja és una fila a df)
    author_means_df = df.copy()

    # Creem mapping cluster -> autors (a partir de df_stress) per plot ràpid
    # Ens assegurem d'excloure NaNs
    authors_by_cluster = {}
    for cluster in clusters:
        auts = df_stress.loc[df_stress['cluster'] == cluster, 'autor'].unique()
        # Convertim a llista i mantenim l'ordre original si fos necessari
        authors_by_cluster[cluster] = list(auts)

    # --- 7) Plot per clúster: línies+punts per autor + línia vermella per mitjana ---
    for idx, cluster in enumerate(clusters):
        ax = axes[idx]

        # Obtenim la mitjana (si no hi és, zeros)
        if cluster in cluster_means_df.index:
            mean_vals = cluster_means_df.loc[cluster].values
        else:
            mean_vals = np.zeros(len(sillabes))

        # Autors d'aquest clúster
        authors = authors_by_cluster.get(cluster, [])
        # Si no hi ha autors, intentem buscar-los al df (fallback)
        if len(authors) == 0:
            # si author names coincideixen amb index de df, prenem els que tenen aquest cluster
            authors = df.index[cluster_series == cluster].tolist()

        # Generem colors únics per autor dins del clúster
        n_authors = max(1, len(authors))
        cmap = plt.get_cmap('tab20')  # paleta amb fins a 20 colors
        author_colors = [cmap(i % cmap.N) for i in range(n_authors)]

        # Plot de cada autor (línea amb punts). Cada línia té etiqueta amb el nom de l'autor
        for i, author in enumerate(authors):
            if author not in author_means_df.index:
                # si no existeix l'autor al df d'autors, saltem-lo
                continue
            author_vals = author_means_df.loc[author].values
            ax.plot(x, author_vals, linestyle='-', marker='None', color=author_colors[i], alpha=0.6,
                    linewidth=1.5, markersize=4, label=str(author))

        # Plot de la mitjana del clúster: línia vermella discontínua amb punts
        ax.plot(x, mean_vals, linestyle='None', marker='x', color='red', markersize=6, label='mitjana clúster', zorder=3)

        # Títol i límits
        ax.set_title(f'{alphabet[idx]}', fontsize=12, fontweight='bold')
        ax.set_ylim(0, 1.05)
        ax.grid(False)

        row = idx // n_cols
        col = idx % n_cols

        # Etiquetatge d'eixos
        if col == 0:
            ax.set_ylabel('tonicitat')
        else:
            ax.set_ylabel('')
        if row == (n_rows - 1):
            ax.set_xlabel('síl·labes')
        else:
            ax.set_xlabel('')

        # X ticks i etiquetes de síl·labes
        ax.set_xticks(x)
        ax.set_xticklabels(sillabes)

        # Llegenda a la dreta (fora del gràfic) amb els autors
        # Si no hi ha autors (només la mitjana), la llegenda tindrà només la mitjana
        #ax.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), frameon=False, fontsize='small')

    # 8) Elimina eixos sobrants
    for j in range(len(clusters), len(axes)):
        fig.delaxes(axes[j])

    # 9) Desa i mostra la figura dels clusters
    # Fem espai a la dreta per a les llegendes
    fig.tight_layout(rect=(0, 0, 0.86, 1))
    fig.savefig(f'gràfics/clústers_{titol}_{llindar}.png', dpi=600, bbox_inches='tight')
    fig.savefig(f'{onepath}/figures/externs/clústers_{titol}_{llindar}.png', dpi=600, bbox_inches='tight')
    plt.show()

    # 10) Peu de figura (exactament com a l'original)
    peu_figura = f"Figura X. Mitjana de la tonicitat sil·làbica per clúster de {titol}.\n"
    # Ordenem els clústers que apareixen en df_stress (ignorant NaN)
    present_clusters = sorted(df_stress['cluster'].dropna().unique())
    for idx, cluster in enumerate(present_clusters):
        autors = df_stress[df_stress['cluster'] == cluster]['autor'].unique()
        autors_str = ', '.join(str(a) for a in autors)
        peu_figura += (
            f"Subgràfic {alphabet[idx]}) representa la mitjana dels valors de tonicitat del clúster format pels autors: {autors_str}.\n"
        )
    print(peu_figura)

    cmap = sns.color_palette("viridis", as_cmap=True)
    vmin, vmax = 0.0, 1.0

    cluster_heatmap_dfs = {}

    width_per_syllable = 0.5
    min_width = 4.0
    height_per_author = 0.3
    min_height = 2.5

    for idx, cluster in enumerate(clusters):
        authors = authors_by_cluster.get(cluster, [])
        if len(authors) == 0:
            authors = df.index[cluster_series == cluster].tolist()

        if len(authors) == 0:
            fig = plt.figure(figsize=(min_width, min_height))
            ax = fig.add_subplot(111)
            ax.axis('off')
            ax.text(0.5, 0.5, 'No authors', ha='center', va='center', fontsize=10)
            ax.set_title(f'{alphabet[idx]}')
            fig.tight_layout()
            fig.savefig(f'gràfics/heatmap_{titol}_{llindar}_cluster_{cluster}.png', dpi=300, bbox_inches='tight')
            fig.savefig(f'{onepath}/figures/externs/heatmap_{titol}_{llindar}_cluster_{cluster}.png', dpi=300, bbox_inches='tight')
            plt.close(fig)
            continue

        try:
            data_matrix = author_means_df.loc[authors, sillabes]
        except KeyError:
            data_matrix = author_means_df.loc[authors, author_means_df.columns.intersection(sillabes)]
            data_matrix = data_matrix.reindex(columns=sillabes, fill_value=np.nan)

        data_matrix = data_matrix.apply(pd.to_numeric, errors='coerce')

        # Compute and append the mean row
        mean_row = pd.DataFrame([data_matrix.mean(axis=0, skipna=True)], columns=data_matrix.columns, index=["Mitjana"])
        data_matrix_with_mean = pd.concat([data_matrix, mean_row], axis=0)

        cluster_heatmap_dfs[cluster] = data_matrix_with_mean.copy()

        n_syll = max(1, len(sillabes))
        n_auth = max(1, data_matrix_with_mean.shape[0])
        fig_w = max(min_width, width_per_syllable * n_syll)
        fig_h = max(min_height, height_per_author * n_auth)

        fig = plt.figure(figsize=(fig_w + 1.0, fig_h + 0.5))
        ax = fig.add_subplot(111)
        sns.heatmap(
            data_matrix_with_mean, ax=ax, cmap=cmap, vmin=vmin, vmax=vmax,
            cbar=True, linewidths=0.3, linecolor='white',
            xticklabels=True, yticklabels=True,
            annot=True, fmt=".2f", annot_kws={"fontsize": 6},
            cbar_kws={"label": "tonicitat", "shrink": 0.6, "aspect": 10}
        )
        ax.set_title(f'{alphabet[idx]}', fontsize=10, fontweight='bold')
        ax.set_xlabel('síl·labes')
        ax.set_ylabel('autor')
        fig.tight_layout()
        fig.savefig(f'gràfics/heatmap_{titol}_{llindar}_cluster_{cluster}.png', dpi=600, bbox_inches='tight')
        fig.savefig(f'{onepath}/figures/externs/heatmap_{titol}_{llindar}_cluster_{cluster}.png', dpi=600, bbox_inches='tight')
        plt.show()
        plt.close(fig)


    """
    # --- Save the DataFrames ---
    # save individual CSVs
    for cluster_id, df_heat in cluster_heatmap_dfs.items():
        csv_path = f'csv/heatmap_{titol}_{llindar}_cluster_{cluster_id}.xlsx'
        df_heat.to_excel(csv_path, index=True)

    # save all clusters into a single Excel workbook with one sheet per cluster
    excel_path = f'csv/heatmaps_{titol}_{llindar}.xlsx'
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        for cluster_id, df_heat in cluster_heatmap_dfs.items():
            sheet_name = f'cluster_{cluster_id}'
            # Excel sheet name max length is 31
            sheet_name = sheet_name[:31]
            df_heat.to_excel(writer, sheet_name=sheet_name)
    """

    return
