from typing import Dict, Optional, Sequence, Tuple, Iterable, List

import numpy as np

from ot_pes.cons import OT_constraints
import pandas as pd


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




def auto_compute_weights(
    eval_df: pd.DataFrame,
    constraints: Optional[Iterable[str]] = None,
    pattern_col: str = 'patró',
    freq_col: str = 'freqüència',
    rel_freq_col: str = 'freqüència relativa',
    peus_col: str = 'peus',
    use_counts: bool = False,
    violation_threshold: float = 0.0,
    power: float = 1.0,
    min_weight: float = 0.5,
    max_weight: float = 2.0,
    normalize_mean: bool = True,
) -> Dict[str, float]:
    """
    Calcula automàticament pesos per a cada restricció segons la "raresa"
    dels patrons que la violen (versió simple i robusta).

    - Si `constraints` és None, s'inferiran totes les columnes excepte freq_col i patró si existeix.
    - Si use_counts=False es fa presència/absència (>violation_threshold), si True es fan servir els comptes.
    - power/min/max controlen la transformació de [0,1] raw -> [min_weight,max_weight].
    - Si normalize_mean=True, escala els pesos perquè la mitjana sigui 1.0.
    """
    # Inferir constraints si cal
    if constraints is None:
        exclude = {pattern_col, peus_col, freq_col, rel_freq_col}
        # no exigir pattern_col aquí; només excloem freq_col
        constraints = [c for c in eval_df.columns if c not in exclude]

    df = eval_df.copy()
    if freq_col not in df.columns:
        raise KeyError(f"Columna de freqüència no trobada: '{freq_col}'")

    # freqüències i raritat per patró (0..1), patrons menys freqüents -> més propers a 1
    freq = pd.to_numeric(df[freq_col], errors='coerce').fillna(0.0).astype(float)
    logf = np.log1p(freq)
    if logf.max() == logf.min():
        norm_logf = np.full_like(logf, 0.5, dtype=float)
    else:
        norm_logf = (logf - logf.min()) / (logf.max() - logf.min())
    rarity = 1.0 - norm_logf  # rarer -> closer to 1

    weights: Dict[str, float] = {}
    for c in constraints:
        col = pd.to_numeric(df.get(c, 0.0), errors='coerce').fillna(0.0).astype(float)
        if use_counts:
            v = col
        else:
            v = (col > violation_threshold).astype(float)

        total_v = v.sum()
        if total_v == 0.0:
            raw = 0.0
        else:
            raw = float((v * rarity).sum() / total_v)  # mitjana ponderada de raritat per restricció

        transformed = raw ** power if power != 1.0 else raw
        w = float(min_weight + (max_weight - min_weight) * transformed)
        weights[c] = w

    if normalize_mean and len(weights) > 0:
        vals = np.array(list(weights.values()), dtype=float)
        mean_val = vals.mean()
        if mean_val != 0.0:
            factor = 1.0 / mean_val
            for k in list(weights.keys()):
                weights[k] = float(weights[k] * factor)

    return weights


def weighted_generate_tableau(
    eval_df: pd.DataFrame,
    weights: Optional[Dict[str, float]] = None,
    constraints: Optional[Iterable[str]] = None,
    pattern_col: str = 'patró',
    freq_col: str = 'freqüència',
    rel_freq_col: str = 'freqüència relativa',
    peus_col: str = 'peus',
    percent_decimals: int = 1,
    complexity_decimals: int = 2,
    use_counts: bool = False,
    violation_threshold: float = 0.0,
    auto_weights_params: Optional[Dict] = None,
    show_zero_constraints: bool = True
) -> pd.DataFrame:
    """
    Genera un tableau on:
      - C és la suma ponderada de violations: C_i = sum_j (v_ij * weight_j)
          (v_ij = count si use_counts True, else 0/1 per > violation_threshold)
      - Si weights és None, s'autocalculen amb auto_compute_weights (auto_weights_params).
      - Les columnes de restricció mostren estrelles '*' segons el nombre de violacions (count).
      - Les columnes de restricció s'ordenen per pes descendent (pes més gran a l'esquerra).
      - La capçalera inferior mostra el pes de cada restricció (format coma decimal).
    """
    # Validacions
    required = [pattern_col, peus_col, freq_col, rel_freq_col]
    missing_required = [c for c in required if c not in eval_df.columns]
    if missing_required:
        raise KeyError(f"Missing required columns: {missing_required}")

    df = eval_df.copy()

    # Inferir constraints si cal (excloem patró, freq i rel_freq)
    if constraints is None:
        exclude = {pattern_col, peus_col, freq_col, rel_freq_col}
        constraints = [c for c in df.columns if c not in exclude]
    constraints = list(constraints)

    # Assegurar columnes existents i numèriques
    for c in constraints:
        if c not in df.columns:
            df[c] = 0
        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0.0)

    # Calcular pesos si no proporcionats
    if weights is None:
        auto_params = auto_weights_params or {}
        weights = auto_compute_weights(
            df,
            constraints=constraints,
            freq_col=freq_col,
            use_counts=auto_params.get('use_counts', use_counts),
            violation_threshold=auto_params.get('violation_threshold', violation_threshold),
            power=auto_params.get('power', 1.0),
            min_weight=auto_params.get('min_weight', 0.5),
            max_weight=auto_params.get('max_weight', 2.0),
            normalize_mean=auto_params.get('normalize_mean', True),
        )

    # Serie de pesos alineada amb constraints
    w_series = pd.Series({c: float(weights.get(c, 1.0)) for c in constraints})

    # Matriu de violacions: counts o binari segons use_counts
    if use_counts:
        V = df[constraints].astype(float)
    else:
        V = (df[constraints] > violation_threshold).astype(float)

    # C = suma ponderada: multiply counts/presences per weights i sumar
    C_values = V.multiply(w_series, axis=1).sum(axis=1)  # float

    # Estrelles per visualització: basades en counts reals (enteres)
    counts_df = df[constraints].apply(pd.to_numeric, errors='coerce').fillna(0.0).astype(int)
    stars_df = counts_df.applymap(lambda x: '*' * int(x) if int(x) > 0 else '')

    # Opcional: eliminar restriccions buides
    if not show_zero_constraints:
        non_empty = [c for c in constraints if (stars_df[c] != '').any()]
        remove = [c for c in constraints if c not in non_empty]
        if remove:
            for c in remove:
                stars_df.drop(columns=c, inplace=True)
                counts_df.drop(columns=c, inplace=True)
            constraints = non_empty
            w_series = w_series.loc[constraints]

    # Ordenar les columnes de restricció per pes descendent
    ordered_constraints = sorted(constraints, key=lambda c: (w_series.get(c, 1.0), c), reverse=True)

    # Preparar DataFrame amb dades numèriques per ordenar
    df_numeric = pd.DataFrame({
        pattern_col: df[pattern_col],
        peus_col: df[peus_col],
        rel_freq_col: pd.to_numeric(df[rel_freq_col], errors='coerce').fillna(0.0),
        freq_col: pd.to_numeric(df[freq_col], errors='coerce').fillna(0.0),
        'C_val': C_values,
    }, index=df.index)



    # Formatejar percentatge i C per mostrar
    def fmt_percent(x):
        fmt = f"{{:,.{percent_decimals}f}}".format(x)
        return fmt.replace('.', ',')

    def fmt_complex(x):
        fmt = f"{{:,.{complexity_decimals}f}}".format(x)
        return fmt.replace('.', ',')

    df_sorted_idx = df.index
    # Construir DataFrame final d'exhibició
    out = pd.DataFrame(index=df_sorted_idx)
    out[pattern_col] = df.loc[df_sorted_idx, pattern_col].values
    out[peus_col] = df.loc[df_sorted_idx, peus_col].values
    out[rel_freq_col] = df.loc[df_sorted_idx, rel_freq_col].map(fmt_percent).values
    out['C'] = df_numeric.loc[df_sorted_idx, 'C_val'].map(fmt_complex).values

    # Afegir columnes d'estrelles en l'ordre determinat
    for c in ordered_constraints:
        if c in stars_df.columns:
            out[c] = stars_df.loc[df_sorted_idx, c].values
        else:
            out[c] = ''

    # Capçalera MultiIndex amb pesos al segon nivell
    top = [pattern_col, peus_col, '%', 'C'] + ordered_constraints
    bottom = ['', '', '', ''] + [("{:.2f}".format(w_series.get(c, 1.0)).rstrip('0').rstrip('.')).replace('.', ',') for c in ordered_constraints]
    out.columns = pd.MultiIndex.from_tuples(list(zip(top, bottom)))

    # Index visible 1..n
    out = out.reset_index(drop=True)
    out.index = range(1, len(out) + 1)

    return out


def ranking_from_weights(weights: Dict[str, float]) -> Dict[str, int]:
    """
    Retorna un diccionari constraint -> rank (1 = major pes) a partir dels pesos.
    """
    sorted_cons: List[str] = sorted(weights.keys(), key=lambda k: (weights[k], k), reverse=True)
    return {con: i + 1 for i, con in enumerate(sorted_cons)}


if __name__ == "__main__":
    # example
    data = pd.DataFrame({
        'patró': ['0101010101', '1001010101', '0010010101', '0101001001', '1010010101', '1001001001', '0011010101',
                  '0101011001', '0100100101', '0010101001'],
        'peus': [["01", "01", "01", "01", "01"], ["10", "01", "01", "01", "01"], ["001", "001", "01", "01"], ["01", "01", "001", "001"],
["10", "10", "01", "01", "01"], ["10", "01", "001", "001"], ["001", "10", "10", "10", "1"], ["01", "01", "01", "10", "01"],
["01", "001", "001", "01"], ["001", "01", "01", "001"]],
        'freqüència': [61698, 17949, 14981, 8527, 7424, 3871, 3361, 3027, 2574, 2524],
        'freqüència relativa': [36.759791, 10.69405, 8.925709, 5.080403, 4.423234, 2.306349, 2.00249, 1.803493,
                                1.533594, 1.503804]
    })

    eval = OT_eval(data)
    # Auto-compute weights (no cal passar ranking)
    weights = auto_compute_weights(
        eval,
        constraints=None,
        freq_col='freqüència',
        use_counts=False,
        power=1.5,
        min_weight=0.5,
        max_weight=3.0,
        normalize_mean=True,
    )

    # Generar tableau on C = suma ponderada de violacions
    tableau = weighted_generate_tableau(
        eval,
        weights=weights,
        constraints=None,
        pattern_col='patró',
        freq_col='freqüència',
        rel_freq_col='freqüència relativa',
        peus_col = 'peus',
        percent_decimals=1,
        complexity_decimals=2,
        use_counts=True,  # si vols comptar múltiples violacions per patró, posa True
        auto_weights_params=None,
        show_zero_constraints=True
    )

    pd.set_option('display.max_columns', None)
    print(tableau.to_string())