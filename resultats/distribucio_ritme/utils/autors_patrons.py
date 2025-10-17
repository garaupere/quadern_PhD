from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt, font_manager
from scipy import stats
from scipy.stats import skew, kurtosis

from descripcio_corpus.utils.style import style_autor as style

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"

def autors_patrons(df):
    autors = (df.groupby('patró')
              .agg(
        frequencia=('patró', 'size'),
        autors=('autor', lambda x: list(sorted(set(x)))),
        num_autors=('autor', lambda x: x.nunique())
    )
              .reset_index()
              )
    plt.figure(figsize=(6, 3))
    plt.hist(autors['num_autors'], bins=30, **style)
    plt.xlabel('autors')
    plt.ylabel('freqüència')
    plt.grid(False)
    plt.tight_layout()
    plt.savefig('gràfics/autors_per_patro.svg')
    plt.show()
    print("Histograma de la distribució del nombre d’autors per patró. L’eix X representa el nombre d’autors diferents que han produït un mateix patró, mentre que l’eix Y indica la freqüència (nombre de patrons) per a cada interval de nombre d’autors. Aquest gràfic permet visualitzar que la majoria de patrons són produïts per un nombre reduït d’autors, mentre que només uns pocs patrons compten amb una participació elevada d’autors. ")
    return autors

def corel_autors_patrons(autors_df):
    # Ordenem per freqüència (opcional)
    relacio_patro_autors = autors_df.sort_values(by='frequencia', ascending=False)

    relacio_patro_autors = relacio_patro_autors  # .head(28)

    relacio_patro_autors.to_csv(f'csv/corelacio_patro_autors.csv',
                                sep=';', index=False, encoding='utf-8')

    # Explora la relació entre la freqüència i el nombre d'autors
    plt.figure(figsize=(6, 6))

    plt.scatter(relacio_patro_autors['num_autors'], relacio_patro_autors['frequencia'], **style, alpha=0.6)
    # plt.title('Relació entre el nombre d\'autors i la freqüència dels patrons comparatius')
    plt.xlabel('autors')
    plt.ylabel('freqüència (log)')
    # plt.xscale('log')
    # Línia de la mitjana (freqüència)
    # plt.axhline(y=relacio_patro_autors['frequencia'].mean(), color='r', linestyle='--', label='Mitjana de freqüència')
    plt.yscale('log')
    # plt.xscale('log')
    plt.tight_layout()
    plt.grid(False)
    plt.tight_layout()
    plt.savefig('gràfics/corel_autors_per_patro.svg')
    plt.show()

    import scipy.stats

    # Pearson correlation
    correlation = relacio_patro_autors['frequencia'].corr(relacio_patro_autors['num_autors'])
    # Spearman correlation (non-parametric)
    spearman_corr, spearman_p = scipy.stats.spearmanr(relacio_patro_autors['frequencia'],
                                                      relacio_patro_autors['num_autors'])

    print(f"Corelació entre el nombre d’autors i la freqüència d’ús dels patrons. El gràfic mostra un diagrama de dispersió en què cada punt representa un patró, amb el nombre d’autors únics a l’eix X (escala lineal) i la quantitat total d’ús a l’eix Y (escala logarítmica). S’observa una associació positiva entre ambdues variables, amb una correlació de Pearson moderada (r = {correlation:.3f}) i una correlació de Spearman gairebé perfecta (ρ = {spearman_corr:.3f}, p < 0.05), fet que indica una relació forta entre el nombre d’autors i la freqüència dels patrons, tot i que la relació no és estrictament lineal.")


def rel_autors_patrons(autors_df, df):
    freq = df['patró'].value_counts().reset_index()
    freq.columns = ['patró', 'quantitat']
    freq = freq.merge(autors_df[['patró', 'num_autors']])
    freq = freq.sort_values(by='quantitat', ascending=False)

    colors_n = plt.colormaps['tab20'].colors
    fig, ax1 = plt.subplots(figsize=(6, 6))

    ax2 = ax1.twinx()

    ax1.plot(freq['patró'], freq['quantitat'], color=colors_n[0], label='patrons')
    ax2.plot(freq['patró'], freq['num_autors'], color=colors_n[1], label='autors')

    ax1.set_xlabel('patrons')
    ax1.set_ylabel('freqüència (log)')
    ax2.set_ylabel('autors')

    # línia de tendència num_autors (no permetis valors negatius)
    z = np.polyfit(range(len(freq['num_autors'])), freq['num_autors'], 1)
    p = np.poly1d(z)
    tendencia_autors = np.maximum(p(range(len(freq['num_autors']))), 0)
    ax2.plot(freq['patró'], tendencia_autors, "--", label='tendència autors', color=colors_n[2])

    # tendència quantitat
    z2 = np.polyfit(range(len(freq['quantitat'])), freq['quantitat'], 1)
    p2 = np.poly1d(z2)
    ax1.plot(freq['patró'], p2(range(len(freq['quantitat']))), '--', label='tendència quantitat', color=colors_n[3])

    ax1.set_yscale('log')
    plt.xticks([])

    fig.legend(loc='upper right', bbox_to_anchor=(0.9, 0.9))
    plt.grid(False)
    plt.savefig('gràfics/rel_patrons_autors.svg', bbox_inches='tight')


    print(
        "\nDistribució de la productivitat i la diversitat d’autors per patró rítmic. La línia blava mostra la quantitat de versos per a cada patró rítmic (eix Y esquerre, escala logarítmica), mentre que la línia blau fluix indica el nombre d’autors diferents que han utilitzat cada patró (eix Y dret). Les línies discontínues groga i taronja representen, respectivament, les tendències generals de la freqüència i del nombre d’autors.")
