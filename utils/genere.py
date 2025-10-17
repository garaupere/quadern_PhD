from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

from utils.style import style_autor, style_verse

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"


def get_genere(df):
    df['gènere'] = df['gènere'].map({0.0: 'Home', 1.0: 'Dona'})
    genere = df.groupby('gènere')['autor'].count().sort_values(ascending=False)
    total_versos = genere.sum()
    autors_genere = df.groupby('gènere')['autor'].nunique()

    # Reordena segons l'ordre del primer gràfic
    autors_genere = autors_genere.reindex(genere.index)
    total_autors = autors_genere.sum()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(5, 1.5), sharey=True)

    # Primer subplot: versos
    max_v = genere.max()
    genere.plot(kind='barh', ax=ax1, **style_verse, xlabel='versos', ylabel='', legend=False)
    ax1.set_xlim(0, max_v * 1.4)
    for i, (g, v) in enumerate(genere.items()):
        percentatge = (v / total_versos) * 100
        ax1.text(v + max_v * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left',
                 fontsize=10, color='black')
    ax1.set_title("A", fontweight='bold')
    ax1.set_yticklabels(genere.index, rotation=0)

    # Segon subplot: autors únics
    max_v2 = autors_genere.max()
    autors_genere.plot(kind='barh', ax=ax2, **style_autor, xlabel='autors', ylabel='', legend=False)
    ax2.set_xlim(0, max_v2 * 1.4)
    for i, (g, v) in enumerate(autors_genere.items()):
        percentatge = (v / total_autors) * 100
        ax2.text(v + max_v2 * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left',
                 fontsize=10, color='black')
    ax2.set_title("B", fontweight='bold')
    ax2.set_yticklabels(autors_genere.index, rotation=0)

    plt.tight_layout()
    plt.savefig('../gràfics/descripcio/gènere.svg')
    plt.show()