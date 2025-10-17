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

def get_varietat(df):
    dialecte = df.groupby('dialecte')['autor'].count().sort_values(ascending=False)
    total_versos = dialecte.sum()

    # Segon dataset: autors únics per dialecte
    autors_dialecte = df.groupby('dialecte')['autor'].nunique()
    # Reordena segons l'ordre del primer gràfic
    autors_dialecte = autors_dialecte.reindex(dialecte.index)
    total_autors = autors_dialecte.sum()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 2), sharey=True)

    # Primer subplot: versos
    max_v = dialecte.max()
    dialecte.plot(kind='barh', ax=ax1, **style_verse, xlabel='versos', ylabel='varietats', legend=False)
    ax1.set_xlim(0, max_v * 1.35)
    for i, (d, v) in enumerate(dialecte.items()):
        percentatge = (v / total_versos) * 100
        ax1.text(v + max_v * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left',
                 fontsize=10, color='black')
    ax1.set_title("A", fontweight='bold')
    ax1.set_yticklabels(dialecte.index, rotation=0)

    # Segon subplot: autors únics
    max_v2 = autors_dialecte.max()
    autors_dialecte.plot(kind='barh', ax=ax2, **style_autor, xlabel='autors', ylabel=None, legend=False)
    ax2.set_xlim(0, max_v2 * 1.35)
    for i, (d, v) in enumerate(autors_dialecte.items()):
        percentatge = (v / total_autors) * 100
        ax2.text(v + max_v2 * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left',
                 fontsize=10, color='black')
    ax2.set_title("B", fontweight='bold')
    ax2.set_yticklabels(autors_dialecte.index, rotation=0)
    ax2.set_ylabel('')  # Evita duplicar y-label

    plt.tight_layout()
    plt.savefig(f'../gràfics/descripcio/varietat.svg')
    plt.show()