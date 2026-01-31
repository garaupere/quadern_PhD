import pandas as pd
from scipy.stats import mode, skew, kurtosis, entropy


def get_stats(dataset) -> pd.DataFrame:
    patrons_metrics = dataset['patró'].nunique()
    freq_metrics = dataset['patró'].value_counts().reset_index()
    patrons_ritmics = dataset['patró_rítmic'].nunique()
    freq_ritmics = dataset['patró_rítmic'].value_counts().reset_index()
    freq_metrics.columns = ['index', 'quantitat']
    freq_ritmics.columns = ['index', 'quantitat']
    # Crear DataFrame amb les estadístiques
    return pd.DataFrame({
        'Estadístic': [
            'Patrons únics',
            'Nombre total de versos',
            'Nombre d\'autors',
            'Mitjana',
            'Mediana',
            'Moda',
            'Desviació estàndard',
            'Valor mínim',
            'Valor màxim',
            'Rang',
            'Asimetria',
            'Curtosi'
        ],
        'Patrons mètrics': [
            patrons_metrics,
            len(dataset),
            len(dataset["autor"].unique()),
            freq_metrics["quantitat"].mean(),
            freq_metrics["quantitat"].median(),
            mode(freq_metrics["quantitat"]).mode,
            freq_metrics["quantitat"].std(),
            freq_metrics["quantitat"].min(),
            freq_metrics["quantitat"].max(),
            freq_metrics["quantitat"].max() - freq_metrics["quantitat"].min(),
            float(format(skew(freq_metrics["quantitat"]), '.3f')),
            float(format(kurtosis(freq_metrics["quantitat"]), '.3f'))
        ],
        'Patrons rítmics': [
            patrons_ritmics,
            len(dataset),
            len(dataset["autor"].unique()),
            freq_ritmics["quantitat"].mean(),
            freq_ritmics["quantitat"].median(),
            mode(freq_ritmics["quantitat"]).mode,
            freq_ritmics["quantitat"].std(),
            freq_ritmics["quantitat"].min(),
            freq_ritmics["quantitat"].max(),
            freq_ritmics["quantitat"].max() - freq_ritmics["quantitat"].min(),
            float(format(skew(freq_ritmics["quantitat"]), '.3f')),
            float(format(kurtosis(freq_ritmics["quantitat"]), '.3f'))
        ]
    })


def shannon_entropy(series):
    counts = series.value_counts().values.astype(float)
    probs = counts / counts.sum()
    return entropy(probs, base=2)   # retorna entropia en bits