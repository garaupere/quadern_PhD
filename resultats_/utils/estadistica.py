import pandas as pd
from scipy.stats import mode, skew, kurtosis, entropy


def get_stats(dataset, metode: str) -> pd.DataFrame:
    patrons_metrics = dataset['patró'].nunique()
    freq_metrics = dataset['patró'].value_counts().reset_index()
    patrons_ritmics = dataset['patró_rítmic'].nunique()
    freq_ritmics = dataset['patró_rítmic'].value_counts().reset_index()
    freq_metrics.columns = ['index', 'quantitat']
    freq_ritmics.columns = ['index', 'quantitat']
    # Crear DataFrame amb les estadístiques
    if metode == 'metre':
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
                str(float(format(len(dataset["autor"].unique()), '.2f'))).removesuffix(".0"),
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
    else:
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
            'Patrons rítmics': [
                patrons_ritmics,
                str(float(format(len(dataset), '.2f'))).removesuffix(".0"),
                str(float(format(len(dataset["autor"].unique()), '.2f'))).removesuffix(".0"),
                str(float(format(freq_ritmics["quantitat"].mean(), '.2f'))).removesuffix(".0"),
                str(float(format(freq_ritmics["quantitat"].median(), '.2f'))).removesuffix(".0"),
                str(float(format(mode(freq_ritmics["quantitat"]).mode, '.2f'))).removesuffix(".0"),
                str(float(format(freq_ritmics["quantitat"].std(), '.2f'))).removesuffix(".0"),
                str(float(format(freq_ritmics["quantitat"].min(), '.2f'))).removesuffix(".0"),
                str(float(format(freq_ritmics["quantitat"].max(), '.2f'))).removesuffix(".0"),
                str(float(
                    format(freq_ritmics["quantitat"].max() - freq_ritmics["quantitat"].min(), '.2f'))).removesuffix(
                    ".0"),
                str(float(format(skew(freq_ritmics["quantitat"]), '.2f'))).removesuffix(".0"),
                str(float(format(kurtosis(freq_ritmics["quantitat"]), '.2f'))).removesuffix(".0")
            ]
        })


def shannon_entropy(series):
    counts = series.value_counts().values.astype(float)
    probs = counts / counts.sum()
    return entropy(probs, base=2)   # retorna entropia en bits