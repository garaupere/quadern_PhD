import numpy as np
import pandas as pd
from matplotlib import pyplot as plt

from utils.style import style_autor


def normalitza_2(data, sillabes):
    data[sillabes] = data[sillabes].map(
        lambda x: 1 if int(x) > 2 else 0)  # 1 si és major que 2, 0 si no ho és
    return data


def normalitza(data, sillabes):
    cols = sillabes if isinstance(sillabes, (list, tuple)) else [sillabes]

    data[cols] = data[cols].map(
        lambda x: 0 if int(x) < 2 else 1)  # 0 si és menor que 2, 1 si és major o igual a 2

    return data


def normalitza_3(data, sillabes):
    cols = sillabes if isinstance(sillabes, (list, tuple)) else [sillabes]

    data[cols] = data[cols].map(lambda x: 0.0 if int(x) < 2 else 0.5 if x == 2 else 1.0)  # 0 si és menor que 2, 1 si és major o igual a 2
    return data


def plot_stress(df):
    sillabes = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10']
    df_mean = df[sillabes].mean()
    df_std = df[sillabes].std()

    x = np.arange(len(sillabes))

    fig, (ax1, ax2) = plt.subplots(ncols=2, figsize=(8, 3), sharey=False)

    # Left: means (no std shown)
    ax1.bar(x, df_mean.values, color='skyblue', edgecolor='black')
    ax1.set_title('A', fontweight='bold')
    ax1.set_xlabel('síl·labes')
    ax1.set_ylabel('tonicitat')
    ax1.set_xticks(x)
    ax1.set_xticklabels(sillabes, rotation=0, ha='right')
    ax1.axhline(y=df_mean.mean(), color='r', linestyle='--', label='mitjana')
    for i, v in enumerate(df_mean.values):
        ax1.text(i, v + 0.03, f"{v:.2f}", ha='center', fontsize=9)

    # Right: std values as bars
    ax2.bar(x, df_std.values, color='lightcoral', edgecolor='black')
    ax2.set_title('B', fontweight='bold')
    ax2.set_xlabel('síl·labes')
    ax2.set_xticks(x)
    ax2.set_xticklabels(sillabes, rotation=0, ha='right')
    ax2.set_ylabel('std')
    ax2.axhline(y=df_std.mean(), color='r', linestyle='--', label='mitjana')
    for i, v in enumerate(df_std.values):
        ax2.text(i, v + 0.03, f"{v:.2f}", ha='center', fontsize=9)

    # Optional: align y-limits for readability (means in [0,1])
    ax1.set_ylim(0, 1.15)
    ax2.set_ylim(0, 1.15)
    ax1.grid(False)
    ax2.grid(False)

    plt.tight_layout()
    plt.grid(False)
    plt.savefig('gràfics/stress.png', dpi=600, bbox_inches='tight')
    plt.show()

    return pd.DataFrame({'sillabes': sillabes, 'mean': df_mean, 'std': df_std})


def plot_stress_prosa():
    df_prosa = pd.read_csv('csv/prosa_mitjanes_controrns.csv', encoding='utf-8', delimiter=';')
    df_prosa.index = [str(i) for i in range(1, 11)]
    means = df_prosa['mean'].values
    stds = df_prosa['std'].values

    x = np.arange(len(means))

    fig, (ax1, ax2) = plt.subplots(ncols=2, figsize=(8, 3), sharex=True)

    # Left: means (no std shown)
    ax1.bar(x, means, color='skyblue', edgecolor='black', alpha=0.9)
    ax1.set_title('A', fontweight='bold')
    ax1.set_xlabel('síl·labes')
    ax1.set_ylabel('tonicitat')
    ax1.set_xticks(x)
    ax1.set_xticklabels(df_prosa.index, rotation=0, ha='right')
    ax1.axhline(y=means.mean(), color='r', linestyle='--', label='Mitjana global')
    for i, v in enumerate(means):
        ax1.text(i, v + 0.03, f"{v:.2f}", ha='center', fontsize=9)
    ax1.set_ylim(0, 1.15)

    # Right: std values as bars
    ax2.bar(x, stds, color='lightcoral', edgecolor='black', alpha=0.9)
    ax2.set_title('B', fontweight='bold')
    ax2.set_xlabel('síl·labes')
    ax2.set_xticks(x)
    ax2.set_xticklabels(df_prosa.index, rotation=0, ha='right')
    ax2.set_ylabel('std')
    ax2.axhline(y=stds.mean(), color='r', linestyle='--', label='Mitjana std')
    for i, v in enumerate(stds):
        ax2.text(i, v + 0.03, f"{v:.2f}", ha='center', fontsize=9)
    ax2.set_ylim(0, 1.15)
    ax1.grid(False)
    ax2.grid(False)

    plt.tight_layout()
    plt.grid(False)
    plt.savefig('gràfics/stress_prosa.png', dpi=600, bbox_inches='tight')
    plt.show()

    return pd.DataFrame({'sillabes': df_prosa.index, 'mean': means, 'std': stds})
