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
                str(len(dataset)).removesuffix(".0"),
                str(len(dataset["autor"].unique())).removesuffix(".0"),
                str(freq_metrics["quantitat"].mean()).removesuffix(".0"),
                str(freq_metrics["quantitat"].median()).removesuffix(".0"),
                str(mode(freq_metrics["quantitat"]).mode).removesuffix(".0"),
                str(freq_metrics["quantitat"].std()).removesuffix(".0"),
                str(freq_metrics["quantitat"].min()).removesuffix(".0"),
                str(freq_metrics["quantitat"].max()).removesuffix(".0"),
                str(freq_metrics["quantitat"].max() - freq_metrics["quantitat"].min()).removesuffix(".0"),
                str(float(format(skew(freq_metrics["quantitat"]), '.3f'))).removesuffix(".0"),
                str(float(format(kurtosis(freq_metrics["quantitat"]), '.3f'))).removesuffix(".0")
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
                str(len(dataset)).removesuffix(".0"),
                str(len(dataset["autor"].unique())).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].mean()).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].median()).removesuffix(".0"),
                str(mode(patrons_ritmics["quantitat"]).mode).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].std()).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].min()).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].max()).removesuffix(".0"),
                str(patrons_ritmics["quantitat"].max() - patrons_ritmics["quantitat"].min()).removesuffix(".0"),
                str(float(format(skew(patrons_ritmics["quantitat"]), '.3f'))).removesuffix(".0"),
                str(float(format(kurtosis(patrons_ritmics["quantitat"]), '.3f'))).removesuffix(".0")
            ]
        })


def shannon_entropy(series):
    counts = series.value_counts().values.astype(float)
    probs = counts / counts.sum()
    return entropy(probs, base=2)   # retorna entropia en bits