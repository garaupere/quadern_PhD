from collections import Counter

import pandas as pd


def marca_ritme(dataset):
    def analitzar_estructura_ritmica(patro: str) -> dict:
        """Analitza un patró rítmic (cadena de '0' i '1') i retorna un dict amb:
        - num_toniques: nombre de tònica ('1')
        - intervals: tupla amb intervals (inicial + entre toniques), amb intervals>3 reemplaçats per 3
        - intervals_coix: nombre d'intervals iguals a 1
        - tipus_ritme: 'binari', 'ternari', 'binari/ternari' o 'mixt' segons la regla
        """
        if not patro:
            return {'num_toniques': 0, 'intervals': None, 'intervals_coix': 0, 'tipus_ritme': 'mixt'}

        # posicions de les tònica (index base 1 tal com a l'original)
        toniques = [i + 1 for i, c in enumerate(patro) if c == '1']

        # construir intervals: primer interval = distància fins la primera tònica; després diferències entre toniques
        if toniques:
            intervals = [toniques[0]] + [toniques[i + 1] - toniques[i] for i in range(len(toniques) - 1)]
        else:
            intervals = []

        # desglossar intervals: intervals > 3 -> 3 (respectant la regla d'un únic peu ternari)
        intervals_desglossats = [i if i <= 3 else 3 for i in intervals]

        intervals_coix_count = sum(1 for i in intervals_desglossats if i == 1)
        intervals_ritme = [i for i in intervals_desglossats if i != 1]

        tipus_ritme = 'mixt'
        if intervals_ritme:
            counts = Counter(intervals_ritme)
            max_count = max(counts.values())
            top_intervals = [ival for ival, cnt in counts.items() if cnt == max_count]

            # mantenim la mateixa política: si 2 i/o 3 estan entre els més repetits, utilitzem-les (i les unim)
            label_map = {2: 'binari', 3: 'ternari'}
            tipus_list = [label_map[i] for i in (2, 3) if i in top_intervals]
            if tipus_list:
                tipus_ritme = '/'.join(tipus_list)
            else:
                tipus_ritme = 'mixt'
        else:
            # si no hi ha intervals de ritme (p. ex. només hi ha 1s o no hi ha intervals), queda 'mixt'
            tipus_ritme = 'mixt'

        return {
            'num_toniques': len(toniques),
            'intervals': tuple(intervals_desglossats) if intervals_desglossats else None,
            'intervals_coix': intervals_coix_count,
            'tipus_ritme': tipus_ritme
        }

    # ---- Aplicació vectoritzada al DataFrame `dataset` ----
    # Assegura't que dataset té la columna 'patró' amb cadenes de '0'/'1'.
    # Les noves columnes que s'afegiran: 'num_toniques', 'intervals', 'intervals_coix', 'tipus_ritme'

    # Aplica la funció a tota la columna i extreu els camps a columnes separades
    resultats = dataset['patró'].apply(analitzar_estructura_ritmica).apply(pd.Series)

    # Assigna/crea les columnes requerides (sobreescriu si ja existien)
    dataset['num_toniques'] = resultats['num_toniques']
    dataset['intervals'] = resultats['intervals']
    dataset['intervals_coix'] = resultats['intervals_coix']
    dataset['tipus_ritme'] = resultats['tipus_ritme']
    return dataset