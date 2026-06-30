import numpy as np
import pandas as pd
from scipy.stats import mode, skew, kurtosis, entropy


def get_stats(dataset, columna) -> pd.DataFrame:
    patrons_metrics = dataset[columna].nunique()
    freq_metrics = dataset[columna].value_counts().reset_index()
    freq_metrics.columns = ['index', 'quantitat']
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
            str(float(format(len(dataset), '.2f'))).removesuffix(".0"),
            str(float(format(len(dataset["nom_autor"].unique()), '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].mean(), '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].median(), '.2f'))).removesuffix(".0"),
            str(float(format(mode(freq_metrics["quantitat"]).mode, '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].std(), '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].min(), '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].max(), '.2f'))).removesuffix(".0"),
            str(float(format(freq_metrics["quantitat"].max() - freq_metrics["quantitat"].min(), '.2f'))).removesuffix(".0"),
            str(float(format(skew(freq_metrics["quantitat"]), '.2f'))).removesuffix(".0"),
            str(float(format(kurtosis(freq_metrics["quantitat"]), '.2f'))).removesuffix(".0")
        ]
    })


def shannon_entropy(series):
    counts = series.value_counts().values.astype(float)
    probs = counts / counts.sum()
    n = len(probs)
    h = entropy(probs, base=2)
    return h / np.log2(n) if n > 1 else 0.0