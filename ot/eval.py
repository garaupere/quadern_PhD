from ot.cons import OT_constraints, enjambment, extrametrical
import pandas as pd


def OT_eval(data):
    """Aquesta funció avalua les restriccions OT per a cada patró"""
    evals = []
    for pattern in data['patró']:
        eval = OT_constraints(pattern).eval()
        evals.append(eval)
    # Disposa l'avaluació en el DataFrame
    cons = OT_constraints('').list_constraints()
    data = pd.concat([data, pd.DataFrame(evals, columns=cons)], axis=1)

    return data



def generate_tableau(eval, ranking):
    """Genera un tableau amb les dades de l'anàlisi OT"""
    if 'alignL' in ranking:
        ranking.pop('alignL')
    if 'extrametricallity' in ranking:
        ranking.pop('extrametricallity')
    jerarquia = list(ranking.keys())
    eval = eval.loc[:, ['patró comparatiu', 'freqüència', 'freqüència relativa'] + jerarquia]

    # Canvia els valors numèrics de les restriccions per * i ** segons el valor en el dataframe
    for con in jerarquia:
        eval[con] = eval[con].map(lambda x: '*' * x if x > 0 else '')
    return eval
