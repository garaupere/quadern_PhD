from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager

from utils.style import style_verse

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"

def get_autors_distribucio(df):
    metriques_autors = pd.DataFrame()
    metriques_autors['versos'] = df.groupby('autor')['1'].count()
    metriques_autors['obres'] = df.groupby('autor')['obra'].nunique()
    metriques_autors['sí·labes'] = df.groupby('autor')['síl·labes mètriques'].sum() + df.groupby('autor')[
        'síl·labes extramètriques'].sum()
    metriques_autors = metriques_autors.sort_values(by='versos', ascending=True)
    total_versos = metriques_autors['versos'].sum()
    max_v = metriques_autors['versos'].max()
    ax = metriques_autors['versos'].plot(kind='barh', figsize=(8, 25), **style_verse)
    ax.set_xlim(0, max_v * 1.12)  # Amplia l'eix X per garantir espai

    for i, (idx, v) in enumerate(metriques_autors['versos'].items()):
        percentatge = (v / total_versos) * 100
        ax.text(v + max_v * 0.01, i, f'{percentatge:.2f}%', va='center', ha='left', fontsize=10, color='black')

    plt.tight_layout()
    plt.savefig('../gràfics/descripcio/metriques_autors.svg')
    plt.show()
    return metriques_autors
