import ast
import glob
import os
from collections import Counter

import numpy as np
import pandas as pd
from gestor import getUSB


#from gestor import getUSB


def normalitza(data):
    """Normalitza els valors de tonicitat, equiparant els accents secundaris als primaris."""
    cols = [str(x) for x in range(1, 11)]
    data[cols] = data[cols].map(
        lambda x: 0 if int(x) < 2 else 1)  # 0 si és menor que 2, 1 si és major o igual a 2
    return data


def normalitza_ritme(data):
    """Normalitza els valors de ritme, equiparant els accents secundaris als primaris."""
    cols = [str(x) for x in range(1, 11)]
    data[cols] = data[cols].map(
        lambda x: 1.0 if int(x) > 2 else 0.0 if int(x) <= 1 else 0.5)  # 4 si és major que 3, sinó es manté el valor
    data['patró_rítmic'] = data[cols].astype(str).agg(''.join, axis=1)
    data['patró_rítmic'] = data['patró_rítmic'].str.replace('0.0', 'W').str.replace('0.5', 's').str.replace('1.0', 'S').replace('0', 'W', ).replace('1', 'S')
    return data


def tipus_ritme(dataset):
    def analitzar_estructura_ritmica(patro: str) -> dict:
        if not patro:
            return {'num_toniques': 0, 'intervals': None, 'intervals_coix': 0, 'tipus_ritme': 'mixt'}

        toniques = [i + 1 for i, c in enumerate(patro) if c == '1']

        if toniques:
            intervals = [toniques[0]] + [toniques[i + 1] - toniques[i] for i in range(len(toniques) - 1)]
        else:
            intervals = []

        intervals_desglossats = [i if i <= 3 else 3 for i in intervals]

        intervals_coix_count = sum(1 for i in intervals_desglossats if i == 1)
        intervals_ritme = [i for i in intervals_desglossats if i != 1]

        if intervals_ritme:
            counts = Counter(intervals_ritme)
            max_count = max(counts.values())
            top_intervals = [ival for ival, cnt in counts.items() if cnt == max_count]

            label_map = {2: 'binari', 3: 'ternari'}
            tipus_list = [label_map[i] for i in (2, 3) if i in top_intervals]
            if tipus_list:
                tipus_ritme = '/'.join(tipus_list)
            else:
                tipus_ritme = 'mixt'
        else:
            tipus_ritme = 'mixt'

        return {
            'num_toniques': len(toniques),
            'intervals': tuple(intervals_desglossats) if intervals_desglossats else None,
            'intervals_coix': intervals_coix_count,
            'tipus_ritme': tipus_ritme
        }

    # Aplicar a la columna 'patró' (com abans)
    resultats = dataset['patró'].apply(analitzar_estructura_ritmica).apply(pd.Series)
    dataset['num_toniques'] = resultats['num_toniques']
    dataset['intervals'] = resultats['intervals']
    dataset['intervals_coix'] = resultats['intervals_coix']
    dataset['tipus_ritme'] = resultats['tipus_ritme']

    return dataset


def tipus_ritme_ritme(dataset):
    def analitzar_estructura_ritmica(patro: str) -> dict:
        if not patro:
            return {'num_toniques': 0, 'intervals': None, 'intervals_coix': 0, 'tipus_ritme': 'mixt'}

        toniques = [i + 1 for i, c in enumerate(patro) if c in ['1', '2']]

        if toniques:
            intervals = [toniques[0]] + [toniques[i + 1] - toniques[i] for i in range(len(toniques) - 1)]
        else:
            intervals = []

        intervals_desglossats = [i if i <= 3 else 3 for i in intervals]

        intervals_coix_count = sum(1 for i in intervals_desglossats if i == 1)
        intervals_ritme = [i for i in intervals_desglossats if i != 1]

        if intervals_ritme:
            counts = Counter(intervals_ritme)
            max_count = max(counts.values())
            top_intervals = [ival for ival, cnt in counts.items() if cnt == max_count]

            label_map = {2: 'binari', 3: 'ternari'}
            tipus_list = [label_map[i] for i in (2, 3) if i in top_intervals]
            if tipus_list:
                tipus_ritme = '/'.join(tipus_list)
            else:
                tipus_ritme = 'mixt'
        else:
            tipus_ritme = 'mixt'

        return {
            'num_toniques': len(toniques),
            'intervals': tuple(intervals_desglossats) if intervals_desglossats else None,
            'intervals_coix': intervals_coix_count,
            'tipus_ritme': tipus_ritme
        }

        # Aplicar a la columna 'patró' (com abans)

    resultats = dataset['patró_rítmic'].apply(analitzar_estructura_ritmica).apply(pd.Series)
    dataset['num_toniques'] = resultats['num_toniques']
    dataset['intervals'] = resultats['intervals']
    dataset['intervals_coix'] = resultats['intervals_coix']
    dataset['tipus_ritme'] = resultats['tipus_ritme']

    return dataset


def clean_import(corpus: str, ritme: bool = False) -> pd.DataFrame:
    # Definir la carpeta i carregar fitxers de forma eficient
    csv_folder = fr"{getUSB()}\corpora\{corpus}\etiquetat\csv"
    csv_files = glob.glob(os.path.join(csv_folder, "*.csv"))
    # Llegim i concatenem amb optimitzacions
    dataset = pd.concat(
        [pd.read_csv(f, sep=';', encoding='utf-8') for f in csv_files],
        ignore_index=True
    )

    # Renombrar columnes
    dataset.rename(columns={'patró comparatiu': 'patró'}, inplace=True)

    # --- gènere ---
    # Vectorialment es mapeja el gènere
    dataset['gènere'] = dataset['gènere'].astype(str).str.replace(',0', '', regex=False)
    dataset['gènere'] = pd.to_numeric(dataset['gènere'], errors='coerce').fillna(0).map({0: 'Home', 1: 'Dona'})

    # --- naixement / defunció ---
    dataset['naixement'] = pd.to_numeric(dataset['naixement'], errors='coerce').fillna(0).astype(int)
    dataset['defunció'] = dataset['defunció'].astype(str).str.replace(',0', '', regex=False)
    dataset['defunció'] = pd.to_numeric(dataset['defunció'], errors='coerce')

    # --- any (millora de process_any_series) ---
    def process_any_vectorized(s: pd.Series) -> pd.Series:
        mask_list_values = s.astype(str).str.startswith('[') & s.astype(str).str.endswith(']')
        s[mask_list_values] = (
            s[mask_list_values]
            .apply(ast.literal_eval)
            .map(lambda v: np.mean(v) if isinstance(v, list) and v else np.nan)
        )
        return s

    dataset['any'] = process_any_vectorized(dataset['any'].astype(str))

    # Normalitzar i ajustar ritmes (ja donat com a funció externa)
    if ritme:
        dataset = normalitza_ritme(dataset)
        dataset = tipus_ritme_ritme(dataset)
    else:
        dataset = normalitza(dataset)  # Ja resol accents secundaris de tonicitat
        dataset = tipus_ritme(dataset)

    return dataset
