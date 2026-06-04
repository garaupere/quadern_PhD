import ast
import glob
import os
from collections import Counter

import numpy as np
import pandas as pd
from gestor import getUSB

pd.set_option("future.no_silent_downcasting", True)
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

    data['patro_ritmic'] = data[cols].astype(str).agg(''.join, axis=1)
    data['patro_ritmic'] = data['patró rítmic'].str.replace('0.0', 'W').str.replace('0.5', 's').str.replace('1.0',
                                                                                                            'S').replace(
        '0', 'W', ).replace('1', 'S')
    return data


def import_corpora(corpus: str, normalitzat=False):
    usb = getUSB() if getUSB() else "E:"
    csv_folder = fr"{usb}\corpus_tesi\corpora\{corpus}\etiquetat\csv"
    csv_files = glob.glob(os.path.join(csv_folder, "*.csv"))
    header = pd.read_csv(csv_files[0], sep=';', encoding='utf-8', nrows=0)

    datasets = pd.concat(pd.read_csv(f, sep=';', encoding='utf-8') for f in csv_files)

    string_cols = ['patro_metric', 'patro_ritmic', 'patro_metric_jerarquic', 'colon_1', 'colon_2'] + [str(s) for s in range(1, 11)]
    for col in string_cols:
        datasets[col] = datasets[col].astype(str).str.replace("'", "", regex=False)

    if normalitzat:
        datasets = normalitza(datasets)
    datasets['longitud_mitjana_mots'] = datasets['longitud_mitjana_mots'].apply(lambda x: float(x))
    datasets['encavalcament'] = datasets['encavalcament'].fillna(False)
    datasets['patro_metric_jerarquic'] = datasets['patro_metric_jerarquic'].str.replace('0', 'W', regex=False)
    datasets['patro_metric_jerarquic'] = datasets['patro_metric_jerarquic'].str.replace('1', 'S', regex=False)
    datasets['patro_metric'] = datasets['patro_metric'].str.replace('0', 'W', regex=False)
    datasets['patro_metric'] = datasets['patro_metric'].str.replace('1', 'S', regex=False)
    datasets['colon_1'] = datasets['colon_1'].str.replace('1', 'S', regex=False)
    datasets['colon_2'] = datasets['colon_2'].str.replace('1', 'S', regex=False)
    datasets['colon_1'] = datasets['colon_1'].str.replace('0', 'W', regex=False)
    datasets['colon_2'] = datasets['colon_2'].str.replace('0', 'W', regex=False)

    datasets['model'] = datasets['model'].fillna('S/M')


    mask = datasets['colon_1'] == 'None'

    try:
        extracted = datasets.loc[mask, 'patro_metric_jerarquic'].str.extract(r'[\[\(]([^\]\)]+)[\]\(]\[[\(]([^\]\)]+)[\]\)]')

        datasets.loc[mask, 'colon_1'] = extracted[0]
        datasets.loc[mask, 'colon_2'] = extracted[1]
    except IndexError:
        pass

    datasets = datasets[~((datasets['model'] == '5+5') & (datasets['5'] == 0))]
    datasets['tipus_cv'] = datasets['tipus_cv'].apply(lambda x: None if x == '[]' else x)
    datasets['tonicitat_cv'] = datasets['tonicitat_cv'].apply(lambda x: None if x == '[]' else x)
    datasets['frontera_cv'] = datasets['frontera_cv'].apply(lambda x: None if x == '[]' else x)
    datasets['vocals_cv'] = datasets['vocals_cv'].apply(lambda x: None if x == '[]' else x)
    datasets['index_cv'] = datasets['index_cv'].apply(lambda x: None if x == '[]' else x)
    datasets['xocs_pos'] = datasets['xocs_pos'].apply(lambda x: None if x == '[]' else x)
    datasets['valls_pos'] = datasets['valls_pos'].apply(lambda x: None if x == '[]' else x)

    # Classificació: si model = 5+5 i correspondencia_model = tall -> cesurat 5+5
    datasets.loc[(datasets['model'] == '5+5') & (datasets['correspondencia_model'] == 'tall'), 'correspondencia_model'] = 'cesura'
    datasets.loc[(datasets['model'] == '5+5') & (datasets['correspondencia_model'] == 'cesura'), 'model'] = '5+5 cesurat'
    datasets.loc[datasets['model'] == '5+5', 'model'] = 'unitari'
    datasets.loc[datasets['model'] == 'S/M', 'model'] = 'unitari'
    datasets.loc[datasets['model'] == '5+5 cesurat', 'model'] = '5+5'



    return datasets


