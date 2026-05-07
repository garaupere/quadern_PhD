"""
Script per aplicar fmt_coma_milers a tots els gràfics del notebook de prosa
"""
import json
import re

# Llegir el notebook
notebook_path = r'C:\PhD Thesis\quadern d' + "'" + r'anàlisis\resultats_\prosa\prosa.ipynb'

with open(notebook_path, 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Iteració sobre totes les celles
modificacions = 0

for cell_idx, cell in enumerate(notebook['cells']):
    if cell['cell_type'] != 'code':
        continue
    
    source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
    original_source = source
    
    # Pattern 1: plt.subplots() seguit de codi amb axes
    # Detectar if es falta la formatació
    
    # Pattern per detectar gràfics amb números que potrebin formatter
    # Detectem línies amb ax.bar, ax.barh, ax.plot, etc.
    
    # Afegir FuncFormatter(fmt_coma_milers) all yaxis o xaxis quan apropiat
    
    # 1. Si hi ha ax.bar, probablement necessita yaxis formatter
    if 'ax.bar' in source or 'ax.barh' in source:
        # Comprovar si ja té formatter
        if 'FuncFormatter(fmt_coma_milers)' not in source:
            # Trobar on afegir el formatter
            # Afegir després del gràfic
            
            lines = source.split('\n')
            new_lines = []
            
            for i, line in enumerate(lines):
                new_lines.append(line)
                
                # Si aquesta línea té ax.bar o ax.barh
                if ('ax.bar(' in line or 'ax.barh(' in line) and 'set_major_formatter' not in source:
                    # Afegir la formatació
                    # Mirar si és barh (horitzontal) o bar (vertical)
                    if 'barh' in line:
                        # Per barh, el formatter va a xaxis
                        indent = len(line) - len(line.lstrip())
                        new_lines.append(' ' * indent + 'ax.xaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))')
                    else:
                        # Per bar, el formatter va a yaxis
                        indent = len(line) - len(line.lstrip())
                        new_lines.append(' ' * indent + 'ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))')
            
            new_source = '\n'.join(new_lines)
            
            if new_source != source:
                source = new_source
                modificacions += 1
    
    # 2. Si hi ha hist
    if 'ax.hist' in source or 'plt.hist' in source:
        if 'FuncFormatter(fmt_coma_milers)' not in source:
            lines = source.split('\n')
            new_lines = []
            added = False
            
            for i, line in enumerate(lines):
                new_lines.append(line)
                
                if ('ax.hist(' in line or 'plt.hist(' in line) and not added:
                    indent = len(line) - len(line.lstrip())
                    new_lines.append(' ' * indent + 'plt.gca().yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))')
                    added = True
            
            new_source = '\n'.join(new_lines)
            
            if new_source != source:
                source = new_source
                modificacions += 1
    
    # 3. Si hi ha scatter o plot
    if ('ax.scatter' in source or 'ax.plot' in source) and 'FuncFormatter' not in source:
        # Aquests probablement volguin y formatter
        lines = source.split('\n')
        new_lines = []
        added = False
        
        for i, line in enumerate(lines):
            new_lines.append(line)
            
            if ('ax.scatter(' in line or 'ax.plot(' in line) and not added and i < len(lines) - 1:
                # Mirar si la següent línia ja té formatter
                if 'set_major_formatter' not in source:
                    indent = len(line) - len(line.lstrip())
                    new_lines.append(' ' * indent + 'ax.yaxis.set_major_formatter(FuncFormatter(fmt_coma_milers))')
                    added = True
        
        new_source = '\n'.join(new_lines)
        
        if new_source != source:
            source = new_source
            modificacions += 1
    
    # Actualitzar la cella si ha canviat
    if source != original_source:
        if isinstance(cell['source'], list):
            cell['source'] = source.split('\n')
            # Afegir newline a les línies excepte l'última
            cell['source'] = [line + '\n' if i < len(cell['source']) - 1 else line 
                             for i, line in enumerate(cell['source'])]
        else:
            cell['source'] = source

print(f"✓ {modificacions} celles modificades")

# Guardar el notebook actualitzat
backup_path = notebook_path.replace('.ipynb', '_backup.ipynb')
with open(backup_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)
print(f"✓ Còpia de seguretat guardada a: {backup_path}")

with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)
print(f"✓ Notebook actualitzat: {notebook_path}")

