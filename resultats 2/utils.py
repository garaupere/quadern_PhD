import numpy as np
import pandas as pd
from scipy.stats import mode, skew, kurtosis


def normalitza(data):
    cols = [str(x) for x in range(1, 11)]
    data[cols] = data[cols].map(
        lambda x: 0 if int(x) < 2 else 1)  # 0 si és menor que 2, 1 si és major o igual a 2
    return data


def expand_pattern(df):
    pattern_matrix = np.zeros((len(df), 10), dtype=int)
    for i, pattern in enumerate(df['patró']):
        for j, char in enumerate(pattern):
            if char == '1':
                pattern_matrix[i, j] = 1
    pattern_df = pd.DataFrame(pattern_matrix, columns=[f'{k + 1}' for k in range(10)])
    return pd.concat([df.reset_index(drop=True), pattern_df], axis=1)


def get_stats(dataset) -> pd.DataFrame:
    col = 'patró'
    patrons = dataset[col].nunique()
    freq = dataset[col].value_counts().reset_index()
    freq.columns = ['index', 'quantitat']
    freq = freq[freq['quantitat'] > 0]
    # Crear DataFrame amb les estadístiques
    return pd.DataFrame({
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
            len(dataset),
            len(dataset["autor"].unique()),
            freq["quantitat"].mean(),
            freq["quantitat"].median(),
            mode(freq["quantitat"]).mode,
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