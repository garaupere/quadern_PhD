from pathlib import Path

import matplotlib
import matplotlib as mpl
import pandas as pd
from matplotlib import pyplot as plt, font_manager
from scipy import stats
from scipy.stats import skew, kurtosis

from utils.style import style_autor as style

fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)
prop = font_manager.FontProperties(fname=fpath)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = prop.get_name()
plt.rcParams.update({'font.size': 10})
plt.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams['axes.unicode_minus'] = False


def get_estadistics(df, patro='patró'):
    global freq
    patrons = df[patro].nunique()
    freq = df[patro].value_counts().reset_index()
    freq.columns = ['index', 'quantitat']
    freq = freq[freq['quantitat'] > 100]
    # Crear DataFrame amb les estadístiques
    estadistiques = pd.DataFrame({
        'Estadística': [
            'Patrons únics',
            'Versos',
            'Autors',
            'Mitjana',
            'Mediana',
            'Moda',
            'Desviació estàndard',
            'Valor mínim',
            'Valor màxim',
            'Rang',
            'Asimetria',
            'Curtosi',
            'Q1',
            'Q3',
            'IQ',
            'Curt',
            'Llarg'
        ],
        'Valor': [
            patrons,
            len(df),
            len(df["autor"].unique()),
            freq["quantitat"].mean(),
            freq["quantitat"].median(),
            stats.mode(freq["quantitat"]).mode,
            freq["quantitat"].std(),
            freq["quantitat"].min(),
            freq["quantitat"].max(),
            freq["quantitat"].max() - freq["quantitat"].min(),
            float(format(skew(freq["quantitat"]), '.3f')),
            float(format(kurtosis(freq["quantitat"]), '.3f')),
            freq["quantitat"].quantile(0.25),
            freq["quantitat"].quantile(0.75),
            freq["quantitat"].quantile(0.75) - freq["quantitat"].quantile(0.25),
            freq["quantitat"].quantile(0.25) - 1.5 * (
                    freq["quantitat"].quantile(0.75) - freq["quantitat"].quantile(0.25)),
            freq["quantitat"].quantile(0.75) + 1.5 * (
                    freq["quantitat"].quantile(0.75) - freq["quantitat"].quantile(0.25))
        ]
    })
    return estadistiques

def patrons_fq(df, patro='patró'):
    patrons = len(df[patro].str.replace('|', '').unique())
    print(f'Hi ha {patrons} patrons únics al corpus sense considerar les subdivisions.')
    df[patro] = df[patro].str.replace('|', '')
    # Calcula la quantitat de cada patró comparatiu
    freq = df[patro].value_counts().reset_index()
    freq.columns = [patro, 'quantitat']
    # filtra els patrons amb quantitat > 1
    freq = freq[freq['quantitat'] > 100]

    # Mostra la quantitat dels patrons comparatius
    freq = freq.sort_values(by='quantitat', ascending=False)
    freq.plot.bar(x=patro, y='quantitat', **style, figsize=(20, 3), legend=False,
                  xticks=[], xlabel='patrons', ylabel='quantitat (log)')
    plt.yscale('log')
    plt.tight_layout()
    plt.grid(False)
    plt.savefig('gràfics/patrons_fq.png', dpi=600)
    plt.show()
    plt.close()

    plt.figure(figsize=(6, 3))

    plt.hist(freq['quantitat'], bins=30, **style)
    plt.yscale('log')
    plt.xlabel('quantitat')
    plt.ylabel('freqüència (log)')
    mean = freq['quantitat'].mean()
    median = freq['quantitat'].median()
    plt.axvline(mean, color='red', linestyle='--', alpha=0.5, label=f'Mitjana: {mean:.1f}')
    plt.axvline(median, color='green', linestyle='--', alpha=0.5, label=f'Mediana: {median:.1f}')
    plt.legend()
    # plt.title('Distribució de la freqüència dels patrons')
    plt.tight_layout()
    plt.grid(False)
    plt.savefig('gràfics/hist_patrons.png', dpi=600)
    plt.show()
    plt.close()
