"""
Script per actualitzar tots els arxius .ipynb per usar wrap_dataframe_to_latex
en lloc de to_latex directament
"""
import json
import re
from pathlib import Path


def update_ipynb_file(filepath):
    """
    Actualitza un arxiu .ipynb perquè usi wrap_dataframe_to_latex
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        notebook = json.load(f)
    
    updated = False
    
    for cell in notebook.get('cells', []):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            original_source = source
            
            # 1. Afegir import si no està present
            if 'wrap_dataframe_to_latex' not in source and 'to_latex' in source:
                # Detectar si ja hi ha imports del módulo utils
                if 'from utils.' in source:
                    # Afegir import després dels altres imports
                    source = re.sub(
                        r'(from utils\.\w+ import .*?\n)',
                        r'\1from utils.latex_utils import wrap_dataframe_to_latex\n',
                        source,
                        count=1
                    )
                    if source == original_source:
                        # Si no s'ha fet match, afegir al principi dels imports de utils
                        source = source.replace(
                            'from utils.',
                            'from utils.latex_utils import wrap_dataframe_to_latex\nfrom utils.'
                        )
                else:
                    # Afegir import al principi
                    if source.startswith('import ') or source.startswith('from '):
                        source = 'from utils.latex_utils import wrap_dataframe_to_latex\n' + source
            
            # 2. Reemplaçar df.to_latex( per wrap_dataframe_to_latex(df,
            # Patró: variable.to_latex(
            pattern = r'(\w+)\.to_latex\('
            if 'to_latex' in source and 'wrap_dataframe_to_latex' not in source:
                source = re.sub(pattern, r'wrap_dataframe_to_latex(\1, ', source)
                
                # Remover escape=False si està present (la nostra funció ja la gestiona)
                source = re.sub(r',\s*escape=False', '', source)
                
                updated = True
            
            # Actualitzar la cel·la si ha canviat
            if source != original_source:
                cell['source'] = source.split('\n')
                # Assegurar que cada línea acabi amb \n excepte la última si no la té
                cell['source'] = [line + '\n' if i < len(cell['source']) - 1 or line else line 
                                   for i, line in enumerate(cell['source'])]
                updated = True
    
    # Guardar l'arxiu actualitzat si ha canviat
    if updated:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(notebook, f, ensure_ascii=False, indent=1)
        return True
    
    return False


# Detectar tots els arxius .ipynb que usen to_latex
resultados_path = Path(r'C:\PhD Thesis\quadern d\'anàlisis\resultats_')
scripts_path = Path(r'C:\PhD Thesis\quadern d\'anàlisis\scripts')

files_to_update = [
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\prosa\prosa.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_genere.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_origen.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_epoca.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_dialecte.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_obra.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\factors_externs\var_per_autoria.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\discussio\discussio.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\resultats_\discussio\ot_exemples.ipynb"),
    Path(r"C:\PhD Thesis\quadern d'anàlisis\scripts\contactes_vocalics.ipynb"),
]

print("Actualitzant arxius .ipynb per usar wrap_dataframe_to_latex...")
for filepath in files_to_update:
    if filepath.exists():
        if update_ipynb_file(filepath):
            print(f"✓ Actualitzat: {filepath.name}")
        else:
            print(f"→ Ja actualitzat o sense to_latex: {filepath.name}")
    else:
        print(f"✗ No trobat: {filepath}")

print("\nProcés completat!")

