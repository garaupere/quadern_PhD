def analitzar_vers(sequencia, model):
    """
    Analitza una seqüència mètrica (WSWSWSWS...) segons un model de síl·labes (ex: 5+5).

    Args:
        sequencia (str): Seqüència de W (dèbil) i S (fort), ex: "SWSWSSWWWS"
        model (str): Model de síl·labes, ex: "5+5"

    Returns:
        str: Seqüència analitzada amb colons entre [] i peus entre (),
             síl·labes W no agrupades es mostren soles sense parèntesis.
             Ex: "[(S)(WS)(WS)][(S)W(WWS)]"
    """

    # Validar entrada
    if not sequencia or not model:
        return ""

    if model == 'unitari':
        model = '5+5'

    # Parsejar el model
    parts = model.split('+')
    sillabes_colons = [int(p) for p in parts]

    # Validar que la seqüència té el nombre correcte de síl·labes
    total_sillabes = sum(sillabes_colons)
    if len(sequencia) != total_sillabes:
        raise ValueError(f"La seqüència té {len(sequencia)} síl·labes però el model en espera {total_sillabes}")

    # Validar que cada colò té almenys 2 síl·labes
    for sillabes in sillabes_colons:
        if sillabes < 2:
            raise ValueError(f"Cada colò ha de tenir almenys 2 síl·labes, se n'ha trobat {sillabes}")

    resultat = []
    posicio = 0

    # Processar cada colò segons el model
    for sillabes_colon in sillabes_colons:
        # Extreure la subseqüència per a aquest colò
        subseq = sequencia[posicio:posicio + sillabes_colon]
        posicio += sillabes_colon

        # Dividir en peus i síl·labes soltes
        elements = dividir_en_peus(subseq)

        # Formatejar el colò
        colon_formatejat = "[" + "".join(elements) + "]"
        resultat.append(colon_formatejat)

    return "".join(resultat)


def dividir_en_peus(subseq):
    """
    Divideix una subseqüència en peus de dreta a esquerra.
    Els peus vàlids són: S (unari), WS (binari), WWS (ternari).
    Les síl·labes W que no es poden agrupar es retornen soles.

    Args:
        subseq (str): Seqüència de W i S

    Returns:
        list: Llista d'elements: peus com "(WS)", "(S)", etc., i W soltes com "W"
    """

    if not subseq:
        return []

    elements = []
    resta = subseq

    # Processar de dreta a esquerra
    while len(resta) > 0:
        # Intentar WWS (3 síl·labes)
        if len(resta) >= 3 and resta[-1] == 'S' and resta[-3:-1] == 'WW':
            elements.insert(0, f"({resta[-3:]})")
            resta = resta[:-3]
        # Intentar WS (2 síl·labes)
        elif len(resta) >= 2 and resta[-1] == 'S' and resta[-2] == 'W':
            elements.insert(0, f"({resta[-2:]})")
            resta = resta[:-2]
        # S unari (peu)
        elif len(resta) == 1 and resta == 'S':
            elements.insert(0, "(S)")
            resta = ""
        # W solt (no pot formar peu, es deixa sense agrupar)
        elif len(resta) >= 1 and resta[-1] == 'W':
            elements.insert(0, resta[-1])
            resta = resta[:-1]
        else:
            raise ValueError(f"No es pot processar la resta: {resta}")

    return elements