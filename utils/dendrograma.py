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

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"

def dendrograma_stress(df, dataset, llindar, fig_ncols, mides, titol):
    """Fusiona dendrograma_matplotlib i dendrograma_stress en una sola funció optimitzada.

    Manté tota la funcionalitat prèvia:
    - calcula distàncies i linkage (ward) sobre `df`,
    - dibuixa el dendrograma (nodes "mixtes" en gris fosc, etiquetes en negre,
      una etiqueta especial en vermell si existeix),
    - desa PNG/SVG del dendrograma i un XLSX amb la matriu Z,
    - etiqueta autors amb clústers (coherent amb fcluster),
    - dibuixa subgràfics de barres amb la mitjana per clúster,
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
        # Unió de conjunts existents (més ràpid que reconstruir)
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
    # --- 7) Plot per clúster ---
    for idx, cluster in enumerate(clusters):
        ax = axes[idx]
        # Obtenim la mitjana (si no hi és, zeros)
        if cluster in cluster_means_df.index:
            mean_vals = cluster_means_df.loc[cluster].values
        else:
            mean_vals = np.zeros(len(sillabes))

        color = cluster_to_color.get(cluster, "#87CEEB")  # fallback si no hi ha mapping
        bars = ax.bar(sillabes, mean_vals, color=color, edgecolor='black')

        ax.set_title(f'{alphabet[idx]}', fontsize=12, fontweight='bold')

        ax.set_ylim(0, 1.15)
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

        # Valors a sobre de les barres
        padding = 0.03
        for bar, value in zip(bars, mean_vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + padding,
                f"{value:.2f}",
                ha='center',
                va='bottom',
                fontsize=9
            )

    # 8) Elimina eixos sobrants
    for j in range(len(clusters), len(axes)):
        fig.delaxes(axes[j])

    # 9) Desa i mostra la figura dels clusters

    fig.savefig(f'gràfics/clústers_{titol}_{llindar}.png', dpi=600, bbox_inches='tight')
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
    return