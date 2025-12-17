from collections import Counter


from collections import Counter
import pandas as pd
import numpy as np

def marca_ritme(dataset):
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

        tipus_ritme = 'mixt'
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

    def normalitza_patro(x):
        if pd.isna(x):
            return ''
        if isinstance(x, (list, tuple, np.ndarray)):
            return ''.join(str(int(bool(v))) for v in x)
        s = str(x)
        digits = [ch for ch in s if ch in '01']
        return ''.join(digits) if digits else s

    # Aplicar a la columna 'patró' (com abans)
    resultats = dataset['patró'].apply(analitzar_estructura_ritmica).apply(pd.Series)
    dataset['num_toniques'] = resultats['num_toniques']
    dataset['intervals'] = resultats['intervals']
    dataset['intervals_coix'] = resultats['intervals_coix']
    dataset['tipus_ritme'] = resultats['tipus_ritme']

    # Nova columna: tipus de ritme per 'norm_patro'
    if 'norm_patro' in dataset.columns:
        norm_resultats = dataset['norm_patro'].apply(normalitza_patro).apply(analitzar_estructura_ritmica).apply(pd.Series)
        dataset['norm_tipus_ritme'] = norm_resultats['tipus_ritme']
    else:
        dataset['norm_tipus_ritme'] = None

    return dataset