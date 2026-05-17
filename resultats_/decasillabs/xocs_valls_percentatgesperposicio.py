# Codi per mostrar xocs i valls com a percentatges respecte del total de cada tipus

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re
from collections import Counter

# Defineix onepath (ajusta segons la teva ruta)
onepath = r"C:\Users\pereg\OneDrive - Universitat de les Illes Balears\Documents\UIB\Estudis oficials\Doctorat en Filologia i Filosofia\Tesi\TESI ESPAI DE TREBALL NET\REDACCIÓ\LaTeX\03_Resultats"
width = 418.25368

# Carrega el dataset si no està en memòria
# %store -r dataset (en Jupyter)

# Funció per detectar les posicions de violacions
def get_violation_positions(pattern, regex):
    if pattern is None: 
        return []
    # Netegem espais per assegurar que la posició 0 és la síl·laba 1
    p = pattern.replace(' ', '')
    return [m.start() + 1 for m in re.finditer(f'(?={regex})', p)]

# Listes per emmagatzemar les síl·labes on comencen les violacions
clash_pos = []
extra_clash_pos = []
lapse_pos = []
extra_lapse_pos = []

for p in dataset['patró rítmic'].dropna():
    clash_pos.extend(get_violation_positions(p, '[12345][12345]'))
    extra_clash_pos.extend(get_violation_positions(p, '[12345][12345][12345]'))
    lapse_pos.extend(get_violation_positions(p, '000'))
    extra_lapse_pos.extend(get_violation_positions(p, '0000'))

# Creació de la taula de freqüències (Síl·labes 1 a 10)
def build_freq_list(pos_list):
    c = Counter(pos_list)
    return [c.get(i, 0) for i in range(1, 11)]

# DataFrame original amb freqüències absolutes
df_posicions_abs = pd.DataFrame({
    'Síl·laba': range(1, 11),
    'Clash': build_freq_list(clash_pos),
    'Extra-Clash': build_freq_list(extra_clash_pos),
    'Lapse': build_freq_list(lapse_pos),
    'Extra-Lapse': build_freq_list(extra_lapse_pos)
}).set_index('Síl·laba')

# Calcular percentatges respecte del total de cada tipus de violació
df_posicions_pct = df_posicions_abs.copy()

# Convertir a percentatges
for col in df_posicions_pct.columns:
    total = df_posicions_abs[col].sum()
    if total > 0:
        df_posicions_pct[col] = (df_posicions_abs[col] / total * 100)

print('='*100)
print('FREQÜÈNCIES ABSOLUTES DE XOCS I VALLS PER POSICIÓ')
print('='*100)
print(df_posicions_abs)
print(f"\nTotal de xocs: {df_posicions_abs['Clash'].sum()}")
print(f"Total de xocs complexos: {df_posicions_abs['Extra-Clash'].sum()}")
print(f"Total de valls: {df_posicions_abs['Lapse'].sum()}")
print(f"Total de valls complexes: {df_posicions_abs['Extra-Lapse'].sum()}")

print("\n" + "="*100)
print('PERCENTATGES DE XOCS I VALLS RESPECTE DEL TOTAL DE CADA TIPUS')
print('='*100)
print(df_posicions_pct.round(2))

# Taula combinada (absolutes i percentatges)
df_combinat = pd.DataFrame()
for col in df_posicions_abs.columns:
    df_combinat[f'{col} (n)'] = df_posicions_abs[col].astype(int)
    df_combinat[f'{col} (%)'] = df_posicions_pct[col].round(2)

print("\n" + "="*100)
print('TAULA COMBINADA (FREQÜÈNCIA ABSOLUTA I PERCENTATGE)')
print('='*100)
print(df_combinat)

# Gràfic amb percentatges
from resultats_.utils.scale_plots import set_size

plt.figure(figsize=set_size(width, 1))

# Definim colors seguint l'estètica (salmon per xocs, green per valls)
plt.plot(df_posicions_pct.index, df_posicions_pct['Clash'], marker='o', label='Xoc', color='salmon', linewidth=2)
plt.plot(df_posicions_pct.index, df_posicions_pct['Lapse'], marker='s', label='Vall', color='seagreen', linewidth=2)

# Línies discontínues per a les versions "Extra"
plt.plot(df_posicions_pct.index, df_posicions_pct['Extra-Clash'], marker='x', linestyle='--', label='Xoc comp.', color='darkred', alpha=0.6)
plt.plot(df_posicions_pct.index, df_posicions_pct['Extra-Lapse'], marker='v', linestyle='--', label='Vall comp.', color='darkgreen', alpha=0.6)

plt.xlabel('Síl·laba d\'inici de la violació', fontsize=12)
plt.ylabel('percentatge (%) respecte del total de cada tipus', fontsize=12)
plt.xticks(range(1, 11))

plt.legend(loc='upper left', bbox_to_anchor=(1, 1), fontsize=10, frameon=False)
plt.grid(axis='y', linestyle=':', alpha=0.6)

plt.tight_layout()
plt.savefig(f'{onepath}/figures/complexitat/xocs_valls_posicions_percentatges.png', dpi=600, bbox_inches='tight')
plt.show()

# Taula LaTeX
print("\n" + "="*100)
print('TAULA EN FORMAT LaTeX')
print('='*100)
latex_table = df_combinat.to_latex(caption="Distribució de xocs i valls per posició de síl·laba (freqüències absolutes i percentatges)", label="tab:xocs_valls_posicio_pct")
print(latex_table)

