"""
Script per reparar la crida a wrap_dataframe_to_latex en var_per_autoria.ipynb
"""
import json
import re

# Llegir l'arxiu
with open(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_autoria.ipynb", 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Buscar i reparar les cel·les amb el problema
count = 0
for cell in notebook.get('cells', []):
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        original_source = source
        
        # Patró para detectar wrap_dataframe_to_latex amb df= al final
        # Buscar: wrap_dataframe_to_latex(\n    column_format=...,\n    ...,\n    df=...
        if 'wrap_dataframe_to_latex(' in source and 'df=' in source:
            # Patró: wrap_dataframe_to_latex(\n    ...paràmetres...,\n    df=
            pattern = r'wrap_dataframe_to_latex\(\n\s+(.*?)df=(\w+)\n\s*\)'
            
            match = re.search(pattern, source, re.DOTALL)
            if match:
                params = match.group(1).strip()
                df_name = match.group(2)
                
                # Reconstruir amb df al principi
                new_call = f"wrap_dataframe_to_latex(\n    df={df_name},\n    {params}\n)"
                
                # Reemplaçar
                source = source[:match.start()] + new_call + source[match.end():]
                print(f"Reparada cel·la {count}: wrap_dataframe_to_latex")
                
                # Actualitzar la cel·la
                cell['source'] = source.split('\n')
                cell['source'] = [line + '\n' if i < len(cell['source']) - 1 else line 
                                   for i, line in enumerate(cell['source'])]

# Guardar l'arxiu
with open(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_autoria.ipynb", 'w', encoding='utf-8') as f:
    json.dump(notebook, f, ensure_ascii=False, indent=1)

print("Notebook reparado!")

