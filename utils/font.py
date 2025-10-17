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
def get_font(df):
    dic_sigles = {
        "Corpus Textual Informatitzat de la Llengua Catalana": "CTILC",
        "Llibre electrònic": "LE",
        "Donatiu de l'autor o curador": "DAC",
        "Corpus Literari Digital de la Càtedra Màrius Torres": "CLD-CMT",
        "Corpus de poesia menorquina": "CPM",
        "Biblioteca Virtual Joan Lluís Vives": "BVJLV"
    }

    df['font'] = df['font'].replace(dic_sigles)
    fonts = df.groupby('font')['1'].count().sort_values(ascending=False)

    # Segon dataset: autors únics per font (amb sigles)
    autors_font = df.groupby('font')['autor'].nunique()
    autors_font = autors_font.reindex(fonts.index)
    total_autors = autors_font.sum()

    # Primer subplot: versos
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 2), sharey=True)
    max_v = fonts.max()
    fonts.plot(kind='barh', ax=ax1, **style_verse, xlabel='versos', ylabel='fonts')
    ax1.set_xlim(0, max_v * 1.5)
    total_versos = fonts.sum()
    for i, (f, v) in enumerate(fonts.items()):
        percentatge = (v / total_versos) * 100
        ax1.text(v + max_v * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left', fontsize=10, color='black')
    ax1.set_title("A", fontweight='bold')

    # Segon subplot: autors únics
    max_v2 = autors_font.max()
    autors_font.plot(kind='barh', ax=ax2, **style_autor, xlabel='autors', ylabel=None)
    ax2.set_xlim(0, max_v2 * 1.5)
    for i, (f, v) in enumerate(autors_font.items()):
        percentatge = (v / total_autors) * 100
        ax2.text(v + max_v2 * 0.02, i, f'{percentatge:.2f}%', va='center', ha='left', fontsize=10, color='black')
    ax2.set_title("B", fontweight='bold')
    ax2.set_ylabel('')
    plt.tight_layout()
    plt.savefig('../gràfics/descripcio/fonts.svg')
    plt.show()

    # Generar llegenda des del diccionari
    llegenda_parts = [f"{sigla} = {nom_complet}" for nom_complet, sigla in dic_sigles.items()]
    llegenda = "Figura X. Distribució de versos i d'autors únics per font.\n" + ", ".join(llegenda_parts)
    print(llegenda)
