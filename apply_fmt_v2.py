"""
Script robust per aplicar fmt_coma_milers a tots els gràfics
Modifica el JSON del notebook directament
"""
import json
import os

# Path del notebook
notebook_path = r"C:\PhD Thesis\quadern d'anàlisis\resultats_\prosa\prosa.ipynb"

print(f"Llegint notebook: {notebook_path}")

with open(notebook_path, 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Guardar backup
backup_path = notebook_path.replace('.ipynb', '_original_backup.ipynb')
with open(backup_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print(f"✓ Backup creat: {backup_path}")

# Funcions per modificar les celles
def add_formatter_to_cell(cell_source, axis_type='y'):
    """Afegeix la formatació FuncFormatter si no existeix"""
    
    # Si ja té formatter, no afegir
    if 'FuncFormatter(fmt_coma_milers)' in cell_source:
        return cell_source
    
    # Afegir formatter al final de la cella, abans del plt.tight_layout o plt.show
    lines = cell_source.split('\n')
    
    # Trobar el lloc per inserir (abans de tight_layout, show, savefig)
    insert_idx = len(lines) - 1
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i].strip()
        if line.startswith('plt.tight_layout') or line.startswith('plt.show') or \
           line.startswith('plt.savefig') or line.startswith('plt.close'):
            insert_idx = i
            break
    
    # Determinar el tipo de formatter a inserir
    if 'fig, ax' in cell_source or 'fig, axes' in cell_source:
        if 'ax.barh' in cell_source or 'axes[' in cell_source and 'barh' in cell_source:
            formatter_line = 'ax.xaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))'
        else:
            formatter_line = 'ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))'
    elif 'plt.gca()' in cell_source:
        formatter_line = 'plt.gca().yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))'
    else:
        return cell_source
    
    # Obtenir la indentació correcta
    indent = '    '
    
    # Inserir la línia
    lines.insert(insert_idx, indent + formatter_line)
    
    return '\n'.join(lines)

# Processar totes les celles
modifications = 0
pattern_cells = []  # Celles amb patrons de gràfics

for cell_idx, cell in enumerate(notebook['cells']):
    if cell['cell_type'] != 'code':
        continue
    
    source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
    
    # Detectar si la cella té gràfics
    graph_keywords = ['plt.subplots', 'fig, ax', 'ax.bar', 'ax.barh', 'ax.plot', 
                      'ax.hist', 'ax.scatter', 'plt.savefig']
    
    has_graph = any(keyword in source for keyword in graph_keywords)
    
    if has_graph:
        # Detectar si necessita modificació
        needs_formatter = (('ax.bar' in source or 'ax.barh' in source or 
                           'fig, ax' in source) and 
                          'FuncFormatter(fmt_coma_milers)' not in source)
        
        if needs_formatter:
            pattern_cells.append((cell_idx, source))
            new_source = add_formatter_to_cell(source)
            
            if new_source != source:
                # Actualitzar la cella
                if isinstance(cell['source'], list):
                    cell['source'] = new_source.split('\n')
                    # Afegir newline a cada línia excepte l'última
                    cell['source'] = [line + '\n' if i < len(cell['source']) - 1 else line 
                                     for i, line in enumerate(cell['source'])]
                else:
                    cell['source'] = new_source
                
                modifications += 1
                print(f"✓ Cel·la {cell_idx} modificada")

print(f"\n>>> Total de cel·les modificades: {modifications}")

# Guardar el notebook actualitzat
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print(f"✓ Notebook actualitzat: {notebook_path}")
print(f"✓ Backup original: {backup_path}")

