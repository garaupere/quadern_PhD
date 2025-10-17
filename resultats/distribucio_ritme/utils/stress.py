import numpy as np
import pandas as pd
from matplotlib import pyplot as plt

from descripcio_corpus.utils.style import style_autor


def normalitza(data, sillabes):
    data[sillabes] = data[sillabes].map(
        lambda x: 1 if int(x) > 1 else 0)  # 1 si és major que 1, 0 si no ho és
    return data

def plot_stress(df):    
    sillabes = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']
    df = normalitza(df, sillabes)
    df_mean = df[sillabes].mean()
    df_std = df[sillabes].std()
    
    plt.figure(figsize=(3, 3))
    df_mean.plot.bar(ylabel='tonicitat', xlabel='síl·labes', color='skyblue', edgecolor='black')
    plt.xticks(rotation=0, ha='right')
    
    # Calcula l'error cap avall i cap amunt
    means = df_mean.values
    stds = df_std.values
    yerr_lower = np.minimum(stds, means)        # no pot baixar de 0
    yerr_upper = np.minimum(stds, 1 - means)    # no pot passar d'1
    yerr = np.array([yerr_lower, yerr_upper])
    
    # Afegeix la desviació estàndard de cada barra, limitant l'error cap avall a 0
    plt.errorbar(
        x=range(len(df_mean)),
        y=df_mean,
        yerr=yerr,
        fmt='o',
        color='black',
        capsize=2.5,
        label='desviació estàndard',
        markersize=3
    )
    
    # Afegeix la mitjana de tonicitat
    plt.axhline(y=df_mean.mean(), color='r', linestyle='--', label='mitjana')
    
    #plt.ylim(0, 1)
    plt.grid(False)
    plt.tight_layout()
    plt.savefig('gràfics/stress.svg', bbox_inches='tight')
    plt.show()
    print(f'Distribució de la tonicitat per síl·laba. El gràfic mostra la distribució de la tonicitat per síl·laba en el corpus analitzat. Cada barra representa la mitjana de tonicitat per a cada síl·laba, on un valor de 1 indica que la síl·laba és tònica i un valor de 0 indica que és àtona. La línia discontínua vermella representa el valor de la mitjana de tonicitat ({round(df_mean.mean(), 2)}) Aquesta visualització permet observar com es distribueixen les síl·labes tòniques i àtones en el corpus.')

    return pd.DataFrame({'sillabes': sillabes, 'mean': df_mean, 'std': df_std})

def plot_stress_prosa():
    df_prosa = pd.read_csv('csv/prosa_mitjanes_controrns.csv', encoding='utf-8', delimiter=';')
    df_prosa.index = [str(i) for i in range(1, 11)]

    means = df_prosa['mean'].values
    stds = df_prosa['std'].values

    # Calcula l'error cap avall i cap amunt (límit dins [0,1])
    yerr_lower = np.minimum(stds, means)
    yerr_upper = np.minimum(stds, 1 - means)
    yerr = np.array([yerr_lower, yerr_upper])

    # Dibuixa les barres
    plt.figure(figsize=(3, 3))
    plt.bar(df_prosa.index, means, **style_autor, alpha=0.8, label='Mitjana tonicitat')
    plt.xticks(rotation=0, ha='right')

    # Afegeix punts de mitjana i error bars
    plt.errorbar(
        x=np.arange(len(means)),
        y=means,
        yerr=yerr,
        fmt='o',
        color='black',
        capsize=2.5,
        label='Desviació estàndard',
        markersize=3
    )

    # Línia de la mitjana global
    plt.axhline(y=means.mean(), color='r', linestyle='--', label='Mitjana global')
    print(means.mean())
    plt.xlabel('síl·labes')
    plt.ylabel('tonicitat')
    plt.ylim(0, 1)
    plt.grid(False)
    plt.tight_layout()
    plt.savefig('gràfics/stress_prosa.svg')
    plt.show()
    print(
        f'Distribució de la tonicitat per síl·laba. El gràfic mostra la distribució de la tonicitat per síl·laba en el corpus auxliar de prosa. Cada barra representa la mitjana de tonicitat per a cada síl·laba, on un valor de 1 indica que la síl·laba és tònica i un valor de 0 indica que és àtona. La línia discontínua vermella representa el valor de la mitjana de tonicitat ({round(means.mean(), 2)}) Aquesta visualització permet observar com es distribueixen les síl·labes tòniques i àtones en el corpus.')
    return pd.DataFrame({'sillabes': df_prosa.index, 'mean': means, 'std': stds})