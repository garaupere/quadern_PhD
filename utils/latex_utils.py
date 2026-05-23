"""
Utilitats per a la formatació de taules LaTeX amb \numprint{}
"""
import re
import pandas as pd


def format_number_with_numprint(value):
    """
    Formata un número per a LaTeX envoltant-lo amb \numprint{}
    """
    if pd.isna(value):
        return value
    
    # Convertir a string
    val_str = str(value).strip()
    
    # Si és una cadena buida o un valor especial, retornar com està
    if not val_str or val_str == 'nan' or val_str == 'NaN':
        return value
    
    # Detectar si és un número
    # Patró per a números enters i decimals, incloent notació científica
    numero_pattern = r'^-?(\d+([.,]\d+)?([eE][+-]?\d+)?|p<0\.\d+)$'
    
    if re.match(numero_pattern, val_str):
        # Si ja està dins \numprint{}, retornar com està
        if val_str.startswith(r'\numprint'):
            return value
        # Si és "p<0.005" o similar, no envoltarem
        if val_str.startswith('p<'):
            return value
        # Envoltar amb \numprint{}
        return rf'\numprint{{{val_str}}}'
    
    return value


def format_dataframe_for_latex(df):
    """
    Formata tots els números d'un DataFrame per a LaTeX amb \numprint{}
    """
    df_copy = df.copy()
    
    # Aplicar la formatació a totes les cel·les numèriques
    for col in df_copy.columns:
        if pd.api.types.is_numeric_dtype(df_copy[col]):
            df_copy[col] = df_copy[col].astype(str).apply(format_number_with_numprint)
        else:
            # Per a columnes de text, aplicar la funció a les cel·les numèriques
            df_copy[col] = df_copy[col].apply(
                lambda x: format_number_with_numprint(x) if isinstance(x, (int, float)) else x
            )
    
    return df_copy


def process_latex_table_string(latex_str):
    """
    Processa una cadena LaTeX de taula per envoltar els números amb \numprint{}
    Evita processar números dins de comandes matemàtiques o altres comandes LaTeX
    """
    # Patró per detectar números en les taules LaTeX, però evitant dins de comandes
    # Es busquen números fora de les comandes LaTeX existents
    
    # Estratègia: processar línea per línea, evitant línies amb comandes especials
    lines = latex_str.split('\n')
    processed_lines = []
    
    for line in lines:
        # Detectar si és una línea de dades (conté símbols de separació de taula &)
        if '&' in line and not line.strip().startswith('\\'):
            # Processem aquesta línea
            # Però evitem números dins de comandes LaTeX (entre $ ... $)
            
            # Protegir comandes LaTeX matemàtiques
            # Primer, extreure les parts matemàtiques
            parts = []
            math_parts = {}
            current_pos = 0
            math_counter = 0
            
            # Buscar blocs matemàtics $ ... $
            import re
            for match in re.finditer(r'\$[^\$]*\$', line):
                # Guardar la part anterior
                if match.start() > current_pos:
                    parts.append(('text', line[current_pos:match.start()]))
                # Guardar la part matemàtica
                placeholder = f"__MATH_{math_counter}__"
                math_parts[placeholder] = match.group(0)
                parts.append(('math', placeholder))
                current_pos = match.end()
                math_counter += 1
            
            # Guardar la resta de la línea
            if current_pos < len(line):
                parts.append(('text', line[current_pos:]))
            
            # Processar només les parts de text
            processed_line = ''
            for part_type, part_content in parts:
                if part_type == 'math':
                    # Recuperar la part matemàtica sense processar
                    processed_line += math_parts[part_content]
                else:
                    # Processar números en aquesta part de text
                    numero_pattern = r'(?<!\\numprint\{)(?<!\\)(\b\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?\b)(?!\})'
                    part_content = re.sub(numero_pattern, r'\\numprint{\1}', part_content)
                    processed_line += part_content
            
            processed_lines.append(processed_line)
        else:
            # Per a altres línies, aplicar processat més conservador
            # Solo als números que no estiguin dins de comandes especials
            if not line.strip().startswith('\\'):
                # Protegir comandes LaTeX
                import re
                math_parts = {}
                current_pos = 0
                math_counter = 0
                
                # Buscar blocs matemàtics
                for match in re.finditer(r'\$[^\$]*\$', line):
                    if re.fullmatch(r'\$\d+\^\d+\$', line):
                        continue  # No el marquem
                    elif match.start() > current_pos:
                        # Processar la part anterior
                        prev_part = line[current_pos:match.start()]
                        numero_pattern = r'(?<!\\numprint\{)(?<!\\)(\b\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?\b)(?!\})'
                        prev_part = re.sub(numero_pattern, r'\\numprint{\1}', prev_part)
                        # Guardar en memory temporal
                    placeholder = f"__MATH_{math_counter}__"
                    math_parts[placeholder] = match.group(0)
                    current_pos = match.end()
                    math_counter += 1
            
            processed_lines.append(line)
    
    return '\n'.join(processed_lines)


def wrap_dataframe_to_latex(
    df=None,
    columns_no_numprint=None,
    index=False,
    format_index_with_numprint=True, # Nou paràmetre per si vols l'índex amb o sense numprint
    **kwargs
):
    """
    Converteix un DataFrame a LaTeX amb \numprint{} només a les columnes numèriques,
    excepte aquelles a columns_no_numprint.
    """
    import pandas as pd

    if df is None and 'df' in kwargs:
        df = kwargs.pop('df')
    if df is None:
        raise ValueError("Es necessita un DataFrame (paràmetre 'df')")
    if columns_no_numprint is None:
        columns_no_numprint = []

    unsupported_params = ['hrules', 'vrules', 'environment']
    for param in unsupported_params:
        kwargs.pop(param, None)
    kwargs['escape'] = False

    # Formatació: només columnes numèriques i no excloses
    df_formatted = df.copy()
    for col in df_formatted.columns:
        is_numeric = pd.api.types.is_numeric_dtype(df_formatted[col])
        if is_numeric and col not in columns_no_numprint:
            df_formatted[col] = df_formatted[col].apply(lambda v: f"\\numprint{{{v}}}" if pd.notnull(v) else "")
        # si no, deixa com està

    # Formatació de l'índex, si vols amb numprint
    if index and format_index_with_numprint:
        # converteix index a str i aplica numprint si tot són enters
        idx_numeric = pd.api.types.is_numeric_dtype(df_formatted.index)
        if idx_numeric:
            df_formatted.index = [
                f"\\numprint{{{v}}}" if pd.notnull(v) else "" for v in df_formatted.index
            ]
        # si vols index sense numprint, comenta les línies anteriors

    latex_str = df_formatted.to_latex(index=index, **kwargs)
    latex_str = latex_str.replace('Continued on next page', r'\textit{Continua a la pàgina següent}')
    latex_str = latex_str.replace('continued from previous page', '(continuació)')

    latex_str = latex_str.replace(r'\begin{table}', r'\begin{table}\centering')
    # No apliquis cap processat extra que afegeixi numprint "en massa" a tot!
    return latex_str
