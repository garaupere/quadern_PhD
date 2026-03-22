# %% md
# # Comparació entre el corpus de decasíl·labs i els corpus en prosa

# Aquest notebook analitza 6 corpora en prosa comparant-los amb els decasíl·labs del corpus DecaCo. 
# S'estudien aspectes rítmics i morfolèxics per entendre les diferències entre vers mesurats i prosa.

# %% md
# ## 0. Configuració inicial i carrega de dades

# %%
# Imports bàsics
from gestor import getUSB
import os
import re
import warnings
warnings.filterwarnings('ignore')

# Imports pandas, numpy
import pandas as pd
import numpy as np
from collections import Counter

# Imports dades
from resultats_.utils.corpus import clean_import
from resultats_.utils.estadistica import shannon_entropy

# Imports matplotlib i estil
from pathlib import Path
from matplotlib import pyplot as plt, font_manager
import matplotlib as mpl
import seaborn as sns

# Imports estadística
from scipy.stats import chi2_contingency, entropy

# Configuració de fonts
fpath = Path(mpl.get_data_path(), r"C:\Users\pereg\AppData\Local\Microsoft\Windows\Fonts\cmunrm.ttf")
font_manager.fontManager.addfont(fpath)

# Configuració LaTeX
tex_fonts = {
    "text.usetex": True,
    "font.family": "serif",
    "axes.labelsize": 12,
    "font.size": 12,
    "legend.fontsize": 12,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12
}
plt.rcParams.update(tex_fonts)

# Configuració matplotlib
mpl.rcParams["xtick.color"] = "black"
mpl.rcParams["ytick.color"] = "black"
mpl.rcParams["xtick.labelcolor"] = "black"
mpl.rcParams["ytick.labelcolor"] = "black"
mpl.rcParams["axes.spines.left"] = True
mpl.rcParams["axes.spines.bottom"] = True
mpl.rcParams["axes.edgecolor"] = "black"
mpl.rcParams["axes.linewidth"] = 0.45
mpl.rcParams['patch.linewidth'] = 0.4

# Imports utils i configuració de paths
from utils.style import style_verse, style_autor
from resultats_.utils.scale_plots import set_size

# %matplotlib inline

onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats"
width = 418.25368

# %% md
# ### Carrega dels corpora

# %%
# Definir llista de corpora a analitzar
corpora = ['DecaCo', 'proverbis', 'biblia', 'corpus_do', 'narrativa', 'viquipedia']

# Carregar els corpora
corpora_df = {}
for corpus in corpora:
    usb_path = f'{getUSB()}/tesi/corpora'
    if corpus in os.listdir(usb_path):
        open_corpus = clean_import(corpus)
        corpora_df[corpus] = open_corpus
        print(f"✓ Carregat {corpus}: {len(open_corpus)} versos, {open_corpus['autor'].nunique()} autors")
    else:
        print(f"✗ Corpus {corpus} no trobat a {usb_path}")

print(f"\nTotal de corpora carregats: {len(corpora_df)}")

# %% md
# ### Funcions auxiliars

# %%
def clash(pattern):
    """Comptar xocs (2+ accents consecutius) en un patró de tonicitat."""
    if pd.isna(pattern) or pattern == '':
        return 0
    xocs = len(re.findall(r'[12345][12345]', str(pattern)))
    return xocs

def lapse(pattern):
    """Comptar valls (2+ síl·labes sense accent) en un patró."""
    if pd.isna(pattern) or pattern == '':
        return 0
    valls = len(re.findall(r'0{2,}', str(pattern)))
    return valls

def calcular_yule_k(freq_series):
    """Calcular K de Yule (mesura de diversitat)."""
    freq_array = freq_series.values
    D = len(freq_array)  # nombre de tipus únics
    if D == 0:
        return np.nan
    
    sum_fi2 = np.sum(freq_array ** 2)
    sum_fi = np.sum(freq_array)
    
    if sum_fi == 0:
        return np.nan
    
    k = (D * (D - 1)) / (2 * (sum_fi2 - sum_fi))
    return k if k > 0 else np.nan

def calcular_shannon_entropy(freq_series):
    """Calcular entropia de Shannon."""
    freq_norm = freq_series / freq_series.sum()
    return -np.sum(freq_norm * np.log2(freq_norm + 1e-10))

# %% md
# ## 1. Introducció: Comparació entre DecaCo i prosa

# %%
# Crear taula descriptiva bàsica dels corpora
stats_corpora = []
for corp_name, corp_df in corpora_df.items():
    stats_corpora.append({
        'Corpus': corp_name,
        'Num. versos': len(corp_df),
        'Num. autors': corp_df['autor'].nunique(),
        'Any mitjà': corp_df['any_num'].mean() if 'any_num' in corp_df.columns else np.nan,
    })

stats_table = pd.DataFrame(stats_corpora)
print(stats_table.to_string(index=False))

# %%
# Gràfic de barres: nombre de versos per corpus
fig, ax = plt.subplots(figsize=(10, 6))
corpus_names = list(corpora_df.keys())
num_versos = [len(corpora_df[c]) for c in corpus_names]

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corpus_names]
ax.bar(corpus_names, num_versos, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Nombre de versos')
ax.set_title('Distribució del nombre de versos per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/num_versos_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 2. Distribució de $n$ patrons mètrics en els diferents corpus

# %%
# Calcular nombre de patrons únics per corpus
patrons_per_corpus = {}
top_patrons = {}

for corp_name, corp_df in corpora_df.items():
    if 'patró' in corp_df.columns:
        patrons_unics = corp_df['patró'].nunique()
        patrons_per_corpus[corp_name] = patrons_unics
        top_patrons[corp_name] = corp_df['patró'].value_counts().head(10)
        print(f"{corp_name}: {patrons_unics} patrons únics")

# %%
# Gràfic de barres: nombre de patrons únics per corpus
fig, ax = plt.subplots(figsize=(10, 6))
corpus_names = list(patrons_per_corpus.keys())
num_patrons = list(patrons_per_corpus.values())

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corpus_names]
ax.bar(corpus_names, num_patrons, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Nombre de patrons mètrics únics')
ax.set_title('Distribució del nombre de patrons mètrics per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
#plt.savefig(f'{onepath}/prosa/patrons_unics_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %%
# Taula dels Top 5 patrons més freqüents per corpus
print("\nTop 5 patrons més freqüents per corpus:")
for corp_name in corpus_names:
    if corp_name in top_patrons:
        print(f"\n{corp_name}:")
        print(top_patrons[corp_name].head(5))

# %% md
# ## 3. Distribució de la diversitat ($K$ de Yule) en els diferents corpus

# %%
# Calcular índexs de diversitat per corpus
diversitat_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'patró' in corp_df.columns:
        freq_patrons = corp_df['patró'].value_counts()
        
        yule_k = calcular_yule_k(freq_patrons)
        shannon = calcular_shannon_entropy(freq_patrons)
        
        # Simpon's D (1 - sum(p_i^2))
        n_total = len(corp_df)
        simpson_d = 1 - np.sum((freq_patrons / n_total) ** 2)
        
        diversitat_stats.append({
            'Corpus': corp_name,
            'Yule K': yule_k,
            'Shannon H': shannon,
            'Simpson D': simpson_d,
            'Num. patrons': len(freq_patrons)
        })
        
        print(f"{corp_name}: Yule K = {yule_k:.4f}, Shannon H = {shannon:.4f}, Simpson D = {simpson_d:.4f}")

diversitat_df = pd.DataFrame(diversitat_stats)
print("\n" + diversitat_df.to_string(index=False))

# %%
# Gràfic de barres: Yule K per corpus (més baix = més diversitat)
fig, ax = plt.subplots(figsize=(10, 6))
corps = diversitat_df['Corpus'].values
yule_vals = diversitat_df['Yule K'].values

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corps]
ax.bar(corps, yule_vals, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Yule K (menys diversitat)')
ax.set_title('Índex de diversitat (Yule K) per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/yule_k_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %%
# Gràfic de barres: Shannon entropy per corpus (més alt = més diversitat)
fig, ax = plt.subplots(figsize=(10, 6))
shannon_vals = diversitat_df['Shannon H'].values

ax.bar(corps, shannon_vals, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Entropia de Shannon (bits)')
ax.set_title('Diversitat de patrons: Entropia de Shannon')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/shannon_entropy_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 4. Distribució de la tonicitat per síl·laba en els diferents corpus

# %%
# Crear matriu de tonicitat per síl·laba i corpus
tonicity_by_syllable = {}

for corp_name, corp_df in corpora_df.items():
    if 'patró' in corp_df.columns:
        # Expandir patró en síl·labes individuals
        patterns = corp_df['patró'].astype(str)
        
        # Crear matriu
        syllable_matrix = np.zeros((len(patterns), 10))
        for i, pattern in enumerate(patterns):
            if len(pattern) >= 10:
                for j in range(10):
                    syllable_matrix[i, j] = int(pattern[j])
        
        # Calcular mitjana per síl·laba
        mean_tonicity = np.mean(syllable_matrix, axis=0)
        std_tonicity = np.std(syllable_matrix, axis=0)
        
        tonicity_by_syllable[corp_name] = {
            'mean': mean_tonicity,
            'std': std_tonicity,
            'matrix': syllable_matrix
        }

# %%
# Heatmap de tonicitat mitjana per síl·laba i corpus
tonicity_data = []
for corp_name, data in tonicity_by_syllable.items():
    tonicity_data.append(data['mean'])

tonicity_array = np.array(tonicity_data)
corpus_names_list = list(tonicity_by_syllable.keys())

fig, ax = plt.subplots(figsize=(12, 6))
sns.heatmap(tonicity_array, 
            xticklabels=[f'{i+1}' for i in range(10)],
            yticklabels=corpus_names_list,
            cmap='RdYlBu_r',
            cbar_kws={'label': 'Mitjana tonicitat'},
            ax=ax,
            vmin=0, vmax=1)
ax.set_xlabel('Posició de síl·laba')
ax.set_ylabel('Corpus')
ax.set_title('Perfil de tonicitat per síl·laba i corpus')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/heatmap_tonicitat_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %%
# Gràfic de línies: perfil de tonicitat per corpus
fig, ax = plt.subplots(figsize=(12, 6))
for corp_name in corpus_names_list:
    mean_values = tonicity_by_syllable[corp_name]['mean']
    linewidth = 2 if corp_name == 'DecaCo' else 1.5
    ax.plot(range(1, 11), mean_values, marker='o', label=corp_name, linewidth=linewidth)

ax.set_xlabel('Posició de síl·laba')
ax.set_ylabel('Mitjana tonicitat')
ax.set_title('Perfil de tonicitat per síl·laba en els corpora')
ax.set_xticks(range(1, 11))
ax.grid(alpha=0.3)
ax.legend()
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/linia_tonicitat_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 5. Distribució de les clàusules rítmiques (subdivisions) en els diferents corpus

# %%
# Analitzar subdivisions per corpus
subdivisio_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'subdivisió' in corp_df.columns:
        subdivisio_counts = corp_df['subdivisió'].value_counts()
        subdivisio_pct = (subdivisio_counts / len(corp_df) * 100).round(2)
        
        print(f"\n{corp_name}:")
        for subtype, count in subdivisio_counts.items():
            pct = subdivisio_pct[subtype]
            print(f"  {subtype}: {count} ({pct}%)")
            
            subdivisio_stats.append({
                'Corpus': corp_name,
                'Subdivisió': subtype,
                'Count': count,
                'Percentage': pct
            })

subdivisio_df = pd.DataFrame(subdivisio_stats)

# %%
# Gràfic de barres agrupades: subdivisions per corpus
fig, ax = plt.subplots(figsize=(12, 6))

corpora_list = subdivisio_df['Corpus'].unique()
subtypes_list = subdivisio_df['Subdivisió'].unique()

x = np.arange(len(corpora_list))
width_bar = 0.2

for i, subtype in enumerate(subtypes_list):
    data = subdivisio_df[subdivisio_df['Subdivisió'] == subtype]['Percentage'].values
    if len(data) < len(corpora_list):
        data = np.concatenate([data, np.zeros(len(corpora_list) - len(data))])
    ax.bar(x + i * width_bar, data, width_bar, label=subtype, edgecolor='black', linewidth=0.5)

ax.set_xlabel('Corpus')
ax.set_ylabel('Percentatge (%)')
ax.set_title('Distribució de les subdivisions rítmiques per corpus')
ax.set_xticks(x + width_bar * (len(subtypes_list) - 1) / 2)
ax.set_xticklabels(corpora_list, rotation=45, ha='right')
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/subdivisions_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 6. Distribució dels nivells accentuals en els diferents corpus

# %%
# Obtenir els patrons de tonicitat més freqüents (Top 20)
tonicity_patterns = {}

for corp_name, corp_df in corpora_df.items():
    if 'patró' in corp_df.columns:
        # Normalitzar patró a binari (0 i 1)
        patterns_clean = []
        for p in corp_df['patró'].astype(str):
            # Convertir a 0 i 1 (si té múltiples nivells, normalitzar)
            clean_p = ''.join(['0' if int(x) == 0 else '1' for x in p[:10]])
            patterns_clean.append(clean_p)
        
        pattern_counts = pd.Series(patterns_clean).value_counts().head(20)
        tonicity_patterns[corp_name] = pattern_counts
        
        print(f"\n{corp_name} - Top 10 patrons de tonicitat:")
        print(pattern_counts.head(10))

# %%
# Heatmap dels 20 patrons de tonicitat més freqüents
# Seleccionar els patrons més comuns a través de tots els corpora
all_patterns = set()
for corp_name in tonicity_patterns:
    all_patterns.update(tonicity_patterns[corp_name].index[:10])
all_patterns = list(all_patterns)[:15]

heatmap_data = []
for corp_name in corpora_df.keys():
    row = []
    for pattern in all_patterns:
        count = tonicity_patterns[corp_name].get(pattern, 0)
        row.append(count)
    heatmap_data.append(row)

fig, ax = plt.subplots(figsize=(14, 6))
sns.heatmap(heatmap_data,
            xticklabels=all_patterns,
            yticklabels=list(corpora_df.keys()),
            cmap='YlOrRd',
            cbar_kws={'label': 'Freqüència'},
            ax=ax,
            annot=False)
ax.set_xlabel('Patró de tonicitat')
ax.set_ylabel('Corpus')
ax.set_title('Patrons de tonicitat més freqüents per corpus')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/heatmap_patrons_tonicitat.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 7. Distribució dels xocs i valls accentuals en els diferents corpus

# %%
# Calcular xocs i valls per corpus
xocs_valls_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'patró' in corp_df.columns:
        # Calcular xocs i valls per cada vers
        xocs = corp_df['patró'].astype(str).apply(clash)
        valls = corp_df['patró'].astype(str).apply(lapse)
        
        xocs_valls_stats.append({
            'Corpus': corp_name,
            'Mitjana xocs': xocs.mean(),
            'Std xocs': xocs.std(),
            'Mitjana valls': valls.mean(),
            'Std valls': valls.std(),
        })
        
        print(f"{corp_name}:")
        print(f"  Mitjana xocs: {xocs.mean():.4f} ± {xocs.std():.4f}")
        print(f"  Mitjana valls: {valls.mean():.4f} ± {valls.std():.4f}")

xocs_valls_df = pd.DataFrame(xocs_valls_stats)

# %%
# Gràfic de barres: xocs i valls per corpus
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

corps = xocs_valls_df['Corpus'].values
xocs_means = xocs_valls_df['Mitjana xocs'].values
valls_means = xocs_valls_df['Mitjana valls'].values

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corps]

ax1.bar(corps, xocs_means, color=colors, edgecolor='black', linewidth=0.8)
ax1.set_ylabel('Mitjana de xocs per vers')
ax1.set_title('Xocs accentuals (accents consecutius)')
ax1.grid(axis='y', alpha=0.3)
ax1.tick_params(axis='x', rotation=45)

ax2.bar(corps, valls_means, color=colors, edgecolor='black', linewidth=0.8)
ax2.set_ylabel('Mitjana de valls per vers')
ax2.set_title('Valls accentuals (síl·labes sense accent)')
ax2.grid(axis='y', alpha=0.3)
ax2.tick_params(axis='x', rotation=45)

plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/xocs_valls_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 8. Distribució de les síl·labes extramètriques en els diferents corpus

# %%
# Analitzar síl·labes extramètriques
extrametic_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'síl·labes extramètriques' in corp_df.columns or 'extramètric' in corp_df.columns:
        col_name = 'síl·labes extramètriques' if 'síl·labes extramètriques' in corp_df.columns else 'extramètric'
        extrametic = corp_df[col_name].fillna(0).astype(int)
        
        extrametic_counts = extrametic.value_counts().sort_index()
        extrametic_pct = (extrametic_counts / len(corp_df) * 100).round(2)
        
        print(f"\n{corp_name}:")
        for num_syl, count in extrametic_counts.items():
            pct = extrametic_pct[num_syl]
            print(f"  {num_syl} síl·labes extra: {count} ({pct}%)")
        
        extrametic_stats.append({
            'Corpus': corp_name,
            'Mitjana': extrametic.mean(),
            'Std': extrametic.std(),
            'Mediana': extrametic.median(),
        })

extrametic_df = pd.DataFrame(extrametic_stats)
print("\n" + extrametic_df.to_string(index=False))

# %%
# Gràfic de caixa (boxplot): síl·labes extramètriques per corpus
data_for_box = []
labels_for_box = []

for corp_name, corp_df in corpora_df.items():
    if 'síl·labes extramètriques' in corp_df.columns or 'extramètric' in corp_df.columns:
        col_name = 'síl·labes extramètriques' if 'síl·labes extramètriques' in corp_df.columns else 'extramètric'
        extrametic = corp_df[col_name].fillna(0).astype(int)
        data_for_box.append(extrametic)
        labels_for_box.append(corp_name)

fig, ax = plt.subplots(figsize=(12, 6))
bp = ax.boxplot(data_for_box, labels=labels_for_box, patch_artist=True)

# Colorar les caixes
for patch, label in zip(bp['boxes'], labels_for_box):
    if label == 'DecaCo':
        patch.set_facecolor('#1f77b4')
    else:
        patch.set_facecolor('#ff7f0e')

ax.set_ylabel('Nombre de síl·labes extramètriques')
ax.set_title('Distribució de síl·labes extramètriques per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/extramètric_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## 9. Comportaments dels mots en els diferents corpus

# %% md
# ### 9.a. Nombre de mots per línia en els diferents corpus

# %%
# Calcular estadístiques de mots per corpus
mots_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'mots' in corp_df.columns:
        mots_data = corp_df['mots'].dropna()
        
        mots_stats.append({
            'Corpus': corp_name,
            'Mitjana': mots_data.mean(),
            'Mediana': mots_data.median(),
            'Std': mots_data.std(),
            'Min': mots_data.min(),
            'Max': mots_data.max(),
        })
        
        print(f"{corp_name}:")
        print(f"  Mitjana: {mots_data.mean():.2f}")
        print(f"  Mediana: {mots_data.median():.2f}")
        print(f"  Std: {mots_data.std():.2f}")

mots_df = pd.DataFrame(mots_stats)
print("\n" + mots_df.to_string(index=False))

# %%
# Gràfic de caixa: distribució de mots per corpus
data_for_mots = []
labels_for_mots = []

for corp_name, corp_df in corpora_df.items():
    if 'mots' in corp_df.columns:
        mots_data = corp_df['mots'].dropna()
        data_for_mots.append(mots_data)
        labels_for_mots.append(corp_name)

fig, ax = plt.subplots(figsize=(12, 6))
bp = ax.boxplot(data_for_mots, labels=labels_for_mots, patch_artist=True)

# Colorar les caixes
for patch, label in zip(bp['boxes'], labels_for_mots):
    if label == 'DecaCo':
        patch.set_facecolor('#1f77b4')
    else:
        patch.set_facecolor('#ff7f0e')

ax.set_ylabel('Nombre de mots per línia')
ax.set_title('Distribució del nombre de mots per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/mots_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %%
# Gràfic de barres: mitjana de mots per corpus
fig, ax = plt.subplots(figsize=(10, 6))
corps = mots_df['Corpus'].values
mitjana_mots = mots_df['Mitjana'].values

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corps]
ax.bar(corps, mitjana_mots, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Mitjana de mots per línia')
ax.set_title('Mitjana del nombre de mots per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/mitjana_mots_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ### 9.b. Longitud de mots per línia en els diferents corpus

# %%
# Calcular longitud mitjana de mots (si està disponible)
# Com a aproximació: nombre de síl·labes / nombre de mots

longitud_stats = []

for corp_name, corp_df in corpora_df.items():
    if 'mots' in corp_df.columns:
        # Aproximació: longitud = nombre de síl·labes / nombre de mots
        # Els patrons tenen sempre 10 síl·labes (decasíl·labs)
        mots_data = corp_df['mots'].dropna()
        longitud_aprox = 10 / mots_data  # síl·labes per mot
        
        longitud_stats.append({
            'Corpus': corp_name,
            'Mitjana síl·labes/mot': longitud_aprox.mean(),
            'Std': longitud_aprox.std(),
            'Min': longitud_aprox.min(),
            'Max': longitud_aprox.max(),
        })
        
        print(f"{corp_name}:")
        print(f"  Mitjana síl·labes per mot: {longitud_aprox.mean():.2f}")
        print(f"  Std: {longitud_aprox.std():.2f}")

longitud_df = pd.DataFrame(longitud_stats)
print("\n" + longitud_df.to_string(index=False))

# %%
# Gràfic de barres: longitud mitjana de mots per corpus
fig, ax = plt.subplots(figsize=(10, 6))
corps = longitud_df['Corpus'].values
mitjana_longitud = longitud_df['Mitjana síl·labes/mot'].values

colors = ['#1f77b4' if c == 'DecaCo' else '#ff7f0e' for c in corps]
ax.bar(corps, mitjana_longitud, color=colors, edgecolor='black', linewidth=0.8)
ax.set_ylabel('Mitjana de síl·labes per mot')
ax.set_title('Longitud mitjana dels mots per corpus')
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{onepath}/prosa/longitud_mots_per_corpus.png', dpi=300, bbox_inches='tight')
plt.show()

# %% md
# ## Resum general: Taula comparativa de tots els corpora

# %%
# Crear una taula de resum amb totes les mètriques
summary_data = []

for corp_name in corpora_df.keys():
    corp_df = corpora_df[corp_name]
    
    # Mètrica 1: nombre de versos
    num_versos = len(corp_df)
    
    # Mètrica 2: nombre de patrons únics
    num_patrons = corp_df['patró'].nunique() if 'patró' in corp_df.columns else np.nan
    
    # Mètrica 3: diversitat (Yule K)
    if 'patró' in corp_df.columns:
        freq_patrons = corp_df['patró'].value_counts()
        yule_k = calcular_yule_k(freq_patrons)
    else:
        yule_k = np.nan
    
    # Mètrica 4: mitjana de xocs
    if 'patró' in corp_df.columns:
        xocs = corp_df['patró'].astype(str).apply(clash)
        mitjana_xocs = xocs.mean()
    else:
        mitjana_xocs = np.nan
    
    # Mètrica 5: mitjana de mots
    mitjana_mots = corp_df['mots'].mean() if 'mots' in corp_df.columns else np.nan
    
    summary_data.append({
        'Corpus': corp_name,
        'Num. versos': int(num_versos),
        'Num. patrons': int(num_patrons) if not np.isnan(num_patrons) else 'N/A',
        'Yule K': f"{yule_k:.4f}" if not np.isnan(yule_k) else 'N/A',
        'Mitjana xocs': f"{mitjana_xocs:.4f}" if not np.isnan(mitjana_xocs) else 'N/A',
        'Mitjana mots': f"{mitjana_mots:.2f}" if not np.isnan(mitjana_mots) else 'N/A',
    })

summary_table = pd.DataFrame(summary_data)
print("\n=== RESUM GENERAL ===")
print(summary_table.to_string(index=False))

# %%
# Guardar el resum en CSV
summary_table.to_csv(f'{onepath}/prosa/resum_comparativa_corpora.csv', index=False)
print(f"\n✓ Resum guardat a: {onepath}/prosa/resum_comparativa_corpora.csv")

