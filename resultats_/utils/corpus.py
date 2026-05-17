import ast
import glob
import os
from collections import Counter

import numpy as np
import pandas as pd
from gestor import getUSB



def normalitza(data):
    """Normalitza els valors de tonicitat, equiparant els accents secundaris als primaris."""
    cols = [str(x) for x in range(1, 11)]
    
    def convert_to_binary(x):
        """Converteix el valor a enter i el normalitza a binari (0 o 1)."""
        try:
            # Neteja quotes, espais i converteix a int
            cleaned = str(x).strip().strip("'\"")
            val = int(cleaned)
            return 0 if val < 2 else 1
        except (ValueError, TypeError):
            return np.nan
    
    data[cols] = data[cols].map(convert_to_binary)
    return data


def normalitza_ritme(data):
    """Normalitza els valors de ritme, equiparant els accents secundaris als primaris."""
    cols = [str(x) for x in range(1, 11)]
    
    def convert_to_ritme(x):
        """Converteix el valor a enter i el normalitza a ritme (0.0, 0.5 o 1.0)."""
        try:
            # Neteja quotes, espais i converteix a int
            cleaned = str(x).strip().strip("'\"")
            val = int(cleaned)
            if val > 2:
                return 1.0
            elif val <= 1:
                return 0.0
            else:
                return 0.5
        except (ValueError, TypeError):
            return np.nan
    
    data[cols] = data[cols].map(convert_to_ritme)
    
    # comprova si el darrer valor és 0.5 i el canvia a 1.0
    data.loc[:, '10'] = data['10'].apply(lambda x: 1.0 if x == 0.5 else x)

    data['patró rítmic'] = data[cols].astype(str).agg(''.join, axis=1)
    data['patró rítmic'] = data['patró rítmic'].str.replace('0.0', 'W').str.replace('0.5', 's').str.replace('1.0', 'S').replace('0', 'W', ).replace('1', 'S')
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

    resultats = dataset['patró rítmic'].apply(analitzar_estructura_ritmica).apply(pd.Series)
    dataset['num_toniques'] = resultats['num_toniques']
    dataset['intervals'] = resultats['intervals']
    dataset['intervals_coix'] = resultats['intervals_coix']
    dataset['tipus_ritme'] = resultats['tipus_ritme']

    return dataset


def clean_import(corpus: str, ritme: bool = False, tall: bool = False) -> pd.DataFrame:
    import pandas as pd
    # Definir la carpeta i carregar fitxers de forma eficient
    usb = getUSB() if getUSB() else "E:"
    csv_folder = fr"{usb}\tesi\corpora\{corpus}\etiquetat\csv"
    csv_files = glob.glob(os.path.join(csv_folder, "*.csv"))
    # Llegim i concatenem amb optimitzacions
    string_cols = {"còlon 1", "còlon 2", "patró", "patró rítmic"}

    def read_csv_with_string_cols(path: str) -> pd.DataFrame:
        header = pd.read_csv(path, sep=';', encoding='utf-8', nrows=0)
        dtype_map = {col: "string" for col in header.columns if col in string_cols}
        return pd.read_csv(path, sep=';', encoding='utf-8', dtype=dtype_map)

    dataset = pd.concat(
        [read_csv_with_string_cols(f) for f in csv_files],
        ignore_index=True
    )

    # Renombrar columnes
    dataset.rename(columns={'patró comparatiu': 'patró'}, inplace=True)
    
    # Garantir que les columnes de patró es llegeixen com a strings
    if 'patró' in dataset.columns:
        dataset['patró'] = dataset['patró'].astype(str)
    if 'patró rítmic' in dataset.columns:
        dataset['patró rítmic'] = dataset['patró rítmic'].astype(str)
    if 'còlon 1' in dataset.columns:
        dataset['còlon 1'] = dataset['còlon 1'].astype(str)
    if 'còlon 2' in dataset.columns:
        dataset['còlon 2'] = dataset['còlon 2'].astype(str)
    # --- gènere ---
    # Vectorialment es mapeja el gènere
    dataset['gènere'] = dataset['gènere'].astype(str).str.replace(',0', '', regex=False)
    dataset['gènere'] = pd.to_numeric(dataset['gènere'], errors='coerce').fillna(0).map({0: 'Home', 1: 'Dona'})

    # --- naixement / defunció ---
    dataset['naixement'] = pd.to_numeric(dataset['naixement'], errors='coerce').fillna(0).astype(int)
    dataset['defunció'] = dataset['defunció'].astype(str).str.replace(',0', '', regex=False)
    dataset['defunció'] = pd.to_numeric(dataset['defunció'], errors='coerce')

    # --- any (millora de process_any_series) ---
    import ast
    import numpy as np
    import pandas as pd

    def process_any_vectorized(s: pd.Series) -> pd.Series:
        """
        Normalitza una sèrie d'anys que pot contenir:
        - números (int/float)
        - strings numèrics ("1993")
        - strings amb llista ("[1991, 1993]")  -> fa la mitjana
        - llistes reals ([1991, 1993])         -> fa la mitjana
        Retorna una Series float amb NaN si no es pot convertir.
        """
        s2 = s.copy()

        # 1) Si ja hi ha llistes reals a la sèrie
        mask_pylist = s2.map(lambda x: isinstance(x, list))
        if mask_pylist.any():
            s2.loc[mask_pylist] = (
                s2.loc[mask_pylist]
                .map(lambda v: np.mean(v) if v else np.nan)
            )

        # 2) Strings que semblen llistes: "[...]"
        s_str = s2.astype(str)
        mask_list_str = s_str.str.match(r"^\s*\[.*\]\s*$", na=False)

        if mask_list_str.any():
            parsed = s2.loc[mask_list_str].map(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            s2.loc[mask_list_str] = parsed.map(
                lambda v: np.mean(v) if isinstance(v, list) and len(v) > 0 else np.nan
            )

        # 3) Converteix la resta a numèric
        return pd.to_numeric(s2, errors="coerce")

    dataset["any_num"] = process_any_vectorized(dataset["any"])
    dataset = dataset.dropna(subset=["any_num"])
    dataset["decada"] = (dataset["any_num"].astype(int) // 10) * 10

    # Normalitzar i ajustar ritmes (ja donat com a funció externa)
    if ritme:
        dataset = normalitza_ritme(dataset)
        dataset = tipus_ritme_ritme(dataset)
    else:
        # converteix els valors de les columnes 1, 2, 3, etc. a int
        sillabes = [str(x) for x in range(1, 11)]
        dataset[sillabes] = dataset[sillabes].apply(lambda x: x.astype(str).str.replace("'", "", regex=False)).apply(lambda x: pd.to_numeric(x, errors='coerce').fillna(0).astype(int))
        #dataset = normalitza(dataset)  # Ja resol accents secundaris de tonicitat
    # Remove quotes from string columns, handling NA values safely
    dataset['patró'] = dataset['patró'].str.replace("'", "", regex=False)
    dataset['patró mètric'] = dataset['patró mètric'].str.replace("'", "", regex=False)
    dataset['patró mètric'] = dataset['patró mètric'].str.replace('0', 'W', regex=False)
    dataset['patró mètric'] = dataset['patró mètric'].str.replace('1', 'S', regex=False)
    dataset['patró'] = dataset['patró'].str.replace('0', 'W', regex=False)
    dataset['patró'] = dataset['patró'].str.replace('1', 'S', regex=False)
    dataset['patró rítmic'] = dataset['patró rítmic'].str.replace("'", "", regex=False)
    dataset['còlon 1'] = dataset['còlon 1'].str.replace("'", "", regex=False)
    dataset['còlon 2'] = dataset['còlon 2'].str.replace("'", "", regex=False)

    return dataset
