from typing import Dict, Optional, List

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from ot_pes.cons import OT_constraints


def OT_eval(data):
    """Aquesta funció avalua les restriccions OT per a cada patró"""
    evals = []
    for pattern in data['patró']:
        eval = OT_constraints(pattern).eval()
        evals.append(eval)
    # Disposa l'avaluació en el DataFrame
    cons = OT_constraints('').list_constraints
    data = pd.concat([data, pd.DataFrame(evals, columns=cons)], axis=1)

    return data


def generate_tableau(eval_df, ranking):
    """Genera un tableau amb les dades de l'anàlisi OT.
    Afegeix les restriccions que falten amb zeros en comptes de saltar-les."""
    ranking = dict(ranking)  # work on a copy

    jerarquia = list(ranking.keys())
    required = ['patró', 'peus', 'freqüència', 'freqüència relativa']
    # Ensure required columns exist
    missing_required = [c for c in required if c not in eval_df.columns]
    if missing_required:
        raise KeyError(f"Missing required columns: {missing_required}")

    # Work on a copy and add missing constraint columns with zeros
    df = eval_df.copy()

    # Use the full ranking order for columns
    cols = required + jerarquia
    table = df.loc[:, cols].copy()

    # Convert constraint columns to integers and map to stars
    for con in jerarquia:
        table[con] = pd.to_numeric(table[con], errors='coerce').fillna(0).astype(int)
        table[con] = table[con].map(lambda x: '*' * x if x > 0 else '')

    table.index = table.index + 1
    return table


def weighted_generate_tableau(
        eval_df: pd.DataFrame,
        ranking: Dict[str, int],
        weights: Optional[Dict[str, float]] = None,
        pattern_col: str = 'patró',
        freq_col: str = 'freqüència',
        rel_freq_col: str = 'freqüència relativa',
        signature_col: str = 'signatura',
        peus_col: str = 'peus',
        percent_decimals: int = 1,
        complexity_decimals: int = 2,
        show_zero_constraints: bool = True
) -> pd.DataFrame:
    """
    Genera un tableau amb columna 'C' (complexitat) = suma ponderada de violacions.
    - eval_df ha d'incloure columnes amb el nom de cada restricció (valors numèrics: counts).
    - ranking: dict amb les restriccions (les claus són els noms que volem ordenar com a columnes).
    - weights: dict nom_restricció -> pes (float). Si falta un pes, s'usa 1.0.
    - Retorna un DataFrame amb MultiIndex de columnes:
        nivell superior: nom de columna ('patró', '%', 'C', noms de restriccions)
        nivell inferior: per a restriccions s'hi mostra el pes (formatat), per a altres columnes ''
    Opcions:
    - show_zero_constraints: si False treu restriccions amb totes cel·les buides.
    - sort_by_C: si True ordena per valor numèric de C (descendent).
    - tie_breaker_by_freq: si True i sort_by_C=True desempata per freq_col (descendent).
    """
    # Validacions bàsiques
    required = [pattern_col, signature_col, peus_col, freq_col, rel_freq_col]
    missing_required = [c for c in required if c not in eval_df.columns]
    if missing_required:
        raise KeyError(f"Missing required columns: {missing_required}")

    df = eval_df.copy()
    weights = weights or {}
    constraint_names = list(ranking.keys())

    # Ensure constraint columns exist and are integer counts
    for con in constraint_names:
        if con not in df.columns:
            df[con] = 0
        df[con] = pd.to_numeric(df[con], errors='coerce').fillna(0).astype(int)

    # Compute numeric C (weighted sum)
    C_values = pd.Series(0.0, index=df.index)
    weight_list = []
    for con in constraint_names:
        w = float(weights.get(con, 1.0))
        weight_list.append(w)
        C_values += df[con].astype(float) * w

    # Formatting helpers (comma as decimal sep)
    def fmt_percent(x):
        fmt = f"{{:,.{percent_decimals}f}}".format(x)
        return fmt.replace('.', ',')

    def fmt_complex(x):
        fmt = f"{{:,.{complexity_decimals}f}}".format(x)
        return fmt.replace('.', ',')

    # Stars representation
    stars_df = pd.DataFrame(index=df.index)
    for con in constraint_names:
        #stars_df[con] = df[con].map(lambda x: '*' * int(x) if int(x) > 0 else '')
        # afegeix entre parèntesis i després de les estrelles el nombre de violacions
        stars_df[con] = df[con].map(lambda x: '*' * int (x) + (f" ({x})" if x > 0 else ''))


    # Prepare output plain frame (with formatted percent and C, plus numeric C for sorting)
    out_plain = pd.DataFrame(index=df.index)
    out_plain[pattern_col] = df[pattern_col]
    out_plain[signature_col] = df[signature_col]
    out_plain[peus_col] = df[peus_col]
    out_plain[freq_col] = pd.to_numeric(df[freq_col], errors='coerce').fillna(0).astype(float)
    out_plain[rel_freq_col] = df[rel_freq_col].map(fmt_percent)
    out_plain['C'] = C_values.map(fmt_complex)
    out_plain['_C_val'] = C_values  # numeric for sorting

    for con in constraint_names:
        out_plain[con] = stars_df[con]

    # Optionally drop constraints that have no stars in any row
    if not show_zero_constraints:
        to_drop = [c for c in constraint_names if (out_plain[c] == '').all()]
        if to_drop:
            out_plain.drop(columns=to_drop, inplace=True)
            # update lists
            constraint_names = [c for c in constraint_names if c not in to_drop]
            weight_list = [weights.get(c, 1.0) for c in constraint_names]

    # Build MultiIndex columns: first-level names, second-level weights (or '' for non-constraints)
    top = required + ['C'] + constraint_names
    bottom = ['', '', '', '', '', ''] + [
        ("{:.2f}".format(weights.get(c, 1.0)).rstrip('0').rstrip('.')).replace('.', ',') for c in constraint_names
    ]
    # Make tuples and MultiIndex
    tuples = list(zip(top, bottom))
    multi_cols = pd.MultiIndex.from_tuples(tuples)

    # Select and order visible columns (exclude internal numeric helper cols)
    visible_cols = required + ['C'] + constraint_names
    out_final = out_plain.loc[:, visible_cols].copy()
    out_final.columns = multi_cols

    # Reindex starting at 1
    out_final.index = range(1, len(out_final) + 1)

    return out_final


def ranking_from_weights(weights: Dict[str, float]) -> Dict[str, int]:
    """
    Retorna un diccionari constraint -> rank (1 = major pes) a partir dels pesos.
    """
    sorted_cons: List[str] = sorted(weights.keys(), key=lambda k: (weights[k], k), reverse=True)
    return {con: i + 1 for i, con in enumerate(sorted_cons)}


def auto_weights(
        eval_df: pd.DataFrame,
        constraints: List[str],
        method: str = "inverse_frequency",
        eps: float = 1e-6,
        normalize: bool = True
) -> Dict[str, float]:
    """
    Calcula pesos automàtics per a restriccions OT.

    Mètodes:
    - 'inverse_mean': pes = 1 / (mitjana de violacions)
    - 'variance': pes = variància de violacions
    """

    weights = {}

    for con in constraints:
        n = len(eval_df)
        vals = pd.to_numeric(eval_df[con], errors='coerce').fillna(0)

        if method == "inverse_frequency":
            freq = (vals > 0).sum() / n
            w = 1.0 / (freq + eps)

        elif method == "variance":
            w = vals.var()

        else:
            raise ValueError(f"Mètode desconegut: {method}")

        weights[con] = float(w)

    if normalize:
        max_w = max(weights.values()) or 1.0
        weights = {k: v / max_w for k, v in weights.items()}

    return weights



if __name__ == "__main__":
    # example
    data = pd.DataFrame({
        'patró': ['0101010101', '1001010101', '0010010101', '0101001001', '1010010101', '1001001001', '0011010101',
                  '0101011001', '0100100101', '0010101001'],
        'peus': [["01", "01", "01", "01", "01"], ["10", "01", "01", "01", "01"], ["001", "001", "01", "01"],
                 ["01", "01", "001", "001"],
                 ["10", "10", "01", "01", "01"], ["10", "01", "001", "001"], ["001", "10", "10", "10", "1"],
                 ["01", "01", "01", "10", "01"],
                 ["01", "001", "001", "01"], ["001", "01", "01", "001"]],
        'freqüència': [61698, 17949, 14981, 8527, 7424, 3871, 3361, 3027, 2574, 2524],
        'freqüència relativa': [36.759791, 10.69405, 8.925709, 5.080403, 4.423234, 2.306349, 2.00249, 1.803493,
                                1.533594, 1.503804]
    })

    eval = OT_eval(data)
    # Auto-compute weights (no cal passar ranking)
    weights = {
        'clash': 3.0,
        'lapse': 2.0
    }  # Generar tableau on C = suma ponderada de violacions
    tableau = weighted_generate_tableau(
        eval,
        weights=weights,
        ranking=ranking_from_weights(weights),
        pattern_col='patró',
        freq_col='freqüència',
        rel_freq_col='freqüència relativa',
        percent_decimals=2,
        complexity_decimals=2,
        show_zero_constraints=True
    )

    pd.set_option('display.max_columns', None)
    print(tableau.to_string())
