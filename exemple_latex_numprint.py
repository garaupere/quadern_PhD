"""
Exemple d'ús de wrap_dataframe_to_latex per a taules LaTeX amb \numprint{}

Aquest script mostra com usar la utilitat latex_utils per formatar automàticament
els números de les taules LaTeX perquè apareguin dins comandes \numprint{}.

\numprint{} és una comanda de LaTeX que formata números segons les configuracions
regionals (separadors de decimals, separadors de milers, etc.)
"""

import pandas as pd
import numpy as np
from utils.latex_utils import wrap_dataframe_to_latex


# Exemple 1: Taula simple de resultats estadístics
print("=" * 60)
print("EXEMPLE 1: Taula de resultats estadístics")
print("=" * 60)

data1 = {
    'Síl·laba': [1, 2, 3, 4, 5],
    r'$\chi^2$': [1.04, 0.16, 4.84, 9.36, 2.35],
    'valor p': [0.308, 0.687, 0.0278, 0.005, 0.125],
    r'$V$ de Cramér': [0.002, 0.001, 0.005, 0.007, 0.004]
}

df1 = pd.DataFrame(data1)

latex1 = wrap_dataframe_to_latex(
    df1,
    index=False,
    column_format='lrrr',
    caption='Resultats del test de χ² i V de Cramér',
    label='tab:example1'
)

print("LaTeX generat:")
print(latex1)
print()


# Exemple 2: Taula amb percentatges
print("=" * 60)
print("EXEMPLE 2: Taula amb percentatges")
print("=" * 60)

data2 = {
    'Gènere': ['Dona', 'Home'],
    '4+6 (%)': [39.82, 36.93],
    '5+5 (%)': [3.10, 4.26],
    '6+4 (%)': [25.65, 23.59],
    'Cap (%)': [31.43, 35.23]
}

df2 = pd.DataFrame(data2)

latex2 = wrap_dataframe_to_latex(
    df2,
    index=False,
    column_format='lrrrr',
    caption='Percentatge de subdivisions rítmiques segons el gènere',
    label='tab:example2'
)

print("LaTeX generat:")
print(latex2)
print()


# Exemple 3: Com s'usaria en un notebook
print("=" * 60)
print("EXEMPLE 3: Codi per usar en un notebook Jupyter")
print("=" * 60)

exemple_notebook = """
# En un notebook Jupyter

import pandas as pd
from utils.latex_utils import wrap_dataframe_to_latex

# Preparar les dades (per exemple, d'un test estadístic)
results = [...]  # Llista de resultats

df_results = pd.DataFrame(results)

# Generar LaTeX amb números formatats
latex_table = wrap_dataframe_to_latex(
    df_results,
    index=False,
    column_format='lrrr',
    caption='Meu títol de taula',
    label='tab:mi_taula'
)

# Guardar en arxiu .tex
with open('taula.tex', 'w', encoding='utf-8') as f:
    f.write(latex_table)

# Afegir a la taula si es necessita
latex_table = latex_table.replace('\\\\begin{table}', '\\\\begin{table}[htbp]\\\\centering')
"""

print(exemple_notebook)
print()


# Exemple 4: Configuració en document LaTeX
print("=" * 60)
print("EXEMPLE 4: Configuració necessària en el document LaTeX")
print("=" * 60)

config_latex = r"""
% En el preàmbul del document LaTeX, afegir:

\usepackage{numprint}

% Configurar \numprint{} per al català:
\npdecimalsign{,}          % Usar coma com a separador decimal
\npseparatesectionmark      % Usar punt com a separador de milers (opcional)

% O si vols utilitzar l'estil English (amb punt com a decimal):
% \npdecimalsign{.}
% \npseparatesectionmark

% Altres opcions útils:
% \npthousandsep{~}         % Usar espai insecable com a separador de milers
% \nprounddigits{2}         % Arrodonir a 2 decimals (si necessari)

% En el body del document, simplement incloure la taula:
\input{taula.tex}
"""

print(config_latex)
print()


# Exemple 5: Beneficis de usar \numprint{}
print("=" * 60)
print("EXEMPLE 5: Beneficis de usar \\numprint{}")
print("=" * 60)

beneficis = """
1. Formatació consistenta: Tots els números es formategen igual
2. Compatibilitat regional: Els números s'adapten a la configuració regional
3. Separació de milers: Automàticament s'afegeixen separadors
4. Conversió decimal: La coma es pot convertir a punt o viceversa
5. Alineació: Els números s'alineen correctament en les taules

Exemple de transformació:
  Sense \numprint{}:  1234.567
  Amb \numprint{}:    \numprint{1234.567}
  
A LaTeX es renderitzaria com:
  Català:   1.234,567 (si configurat per a català)
  English:  1,234.567 (si configurat per a English)
"""

print(beneficis)

