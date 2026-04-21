# Documentació: Números en taules LaTeX amb \numprint{}

## Descripció General

S'ha implementat un sistema per envoltar automàticament tots els números de les taules LaTeX amb la comanda `\numprint{}`. Aquesta comanda de LaTeX permet formatar els números de manera consistenta i compatible amb les configuracions regionals.

## Arxius Creats

### 1. **utils/latex_utils.py**
   - Utilitat principal que conté les funcions per formatar números amb `\numprint{}`
   - Funcions principals:
     - `format_number_with_numprint(value)`: Formata un único número
     - `format_dataframe_for_latex(df)`: Formata tot un DataFrame
     - `wrap_dataframe_to_latex(df, **kwargs)`: Substitució directa per `df.to_latex()`

### 2. **update_latex_tables.py**
   - Script que actualitza automàticament tots els arxius `.ipynb`
   - Reemplaça les crides a `df.to_latex()` per `wrap_dataframe_to_latex(df, ...)`
   - S'ha executat amb èxit en 10 arxius Jupyter

### 3. **exemple_latex_numprint.py**
   - Exemples d'ús de la utilitat
   - Demostra com usar-la en notebooks

## Com Usar

### En un notebook Jupyter

```python
import pandas as pd
from utils.latex_utils import wrap_dataframe_to_latex

# Crear el DataFrame (p.ex., amb resultats estadístics)
df_results = pd.DataFrame({
    'Síl·laba': [1, 2, 3],
    r'$\chi^2$': [1.04, 0.16, 4.84],
    'valor p': [0.308, 0.687, 0.0278],
})

# Generar LaTeX amb números formatats automàticament
latex_table = wrap_dataframe_to_latex(
    df_results,
    index=False,
    column_format='lrrr',
    caption='Resultats estadístics',
    label='tab:stats'
)

# Guardar en arxiu
with open('taula.tex', 'w', encoding='utf-8') as f:
    f.write(latex_table)
```

### Configuració en document LaTeX

En el preàmbul del vostre document LaTeX, configurar `numprint`:

```latex
\usepackage{numprint}

% Per a català (coma com a separador decimal)
\npdecimalsign{,}
\npseparatesectionmark

% Per a English (punt com a separador decimal)
% \npdecimalsign{.}
% \npseparatesectionmark
```

## Arxius Actualitzats

Els 10 arxius `.ipynb` següents han estat actualitzats per usar `wrap_dataframe_to_latex`:

1. ✓ `resultats_\prosa\prosa.ipynb`
2. ✓ `resultats_\factors_externs\var_per_genere.ipynb`
3. ✓ `resultats_\factors_externs\var_per_origen.ipynb`
4. ✓ `resultats_\factors_externs\var_per_epoca.ipynb`
5. ✓ `resultats_\factors_externs\var_per_dialecte.ipynb`
6. ✓ `resultats_\factors_externs\var_per_obra.ipynb`
7. ✓ `resultats_\factors_externs\var_per_autoria.ipynb`
8. ✓ `resultats_\discussio\discussio.ipynb`
9. ✓ `resultats_\discussio\ot_exemples.ipynb`
10. ✓ `scripts\contactes_vocalics.ipynb`

## Exemple de sortida

### Input (DataFrame de Pandas):
```
  Síl·laba  $\chi^2$  valor p  $V$ de Cramér
0        1      1.04     0.308          0.002
1        2      0.16     0.687          0.001
2        3      4.84    0.0278          0.005
```

### Output (LaTeX):
```latex
\begin{table}[htbp]
\centering
\caption{Resultats del test de $\chi^2$ i $V$ de Cramér}
\label{tab:stats}
\begin{tabular}{lrrr}
\toprule
Síl·laba & $\chi^2$ & valor $p$ & $V$ de Cramér \\
\midrule
1 & \numprint{1.04} & \numprint{0.308} & \numprint{0.002} \\
2 & \numprint{0.16} & \numprint{0.687} & \numprint{0.001} \\
3 & \numprint{4.84} & \numprint{0.0278} & \numprint{0.005} \\
\bottomrule
\end{tabular}
\end{table}
```

## Renderització en LaTeX

En el document LaTeX compilat, els números apareixeran formattats segons la configuració regional:

### Amb `\npdecimalsign{,}` (Català):
```
1 & 1,04 & 0,308 & 0,002
2 & 0,16 & 0,687 & 0,001
3 & 4,84 & 0,0278 & 0,005
```

### Amb `\npdecimalsign{.}` (English):
```
1 & 1.04 & 0.308 & 0.002
2 & 0.16 & 0.687 & 0.001
3 & 4.84 & 0.0278 & 0.005
```

## Beneficis

1. **Consistència**: Tots els números es formategen igual
2. **Flexibilitat**: Es pot canviar el format regional modificant la configuració LaTeX
3. **Automatització**: No cal formatear manualment cada número
4. **Compatibilitat**: Treballa amb tots els números (enters, decimals, notació científica)
5. **Mantenibilitat**: Si es canvia un valor en el DataFrame, LaTeX autoàticament aplicarà el format correcte

## Notes Importants

- La comanda `escape=False` és necessaria en la crida a `to_latex()` per que les comandes LaTeX es renderitzin correctament
- Els números ja dins `\numprint{}` no es reemplacen (es detecta automàticament)
- Els valors especials com "p<0.005" es deixen com estan (no s'envolten amb `\numprint{}`)
- Els valors `NaN` o buits es gestionen correctament

## Manteniment Futur

Si es creen nous notebooks amb taules LaTeX, usar `wrap_dataframe_to_latex` en lloc de `df.to_latex()` de forma directa. Per actualitzar tot el workspace de cop, executar:

```bash
python update_latex_tables.py
```

---

**Data de creació**: Abril 2026  
**Versió**: 1.0  
**Estat**: Implementat i provat

