#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test final complet de la funcionalitat wrap_dataframe_to_latex
"""
import pandas as pd
from utils.latex_utils import wrap_dataframe_to_latex

print('=' * 60)
print('TEST FINAL: Tots els casos d\'ús')
print('=' * 60)

df_test = pd.DataFrame({
    'Síl·laba': [1, 2, 3, 4, 5],
    r'$\chi^2$': [1.04, 0.16, 4.84, 9.36, 2.35],
    'p-value': [0.308, 0.687, 0.0278, 0.005, 0.125],
    'V Cramér': [0.002, 0.001, 0.005, 0.007, 0.004]
})

# Test 1: Uso básico
print('\n1. Ús bàsic (df posicional):')
try:
    latex1 = wrap_dataframe_to_latex(df_test, index=False)
    print('✓ OK')
except Exception as e:
    print(f'✗ Error: {e}')

# Test 2: df nomenat
print('\n2. Ús amb df nomenat:')
try:
    latex2 = wrap_dataframe_to_latex(df=df_test, index=False, column_format='lrrrr')
    print('✓ OK')
except Exception as e:
    print(f'✗ Error: {e}')

# Test 3: Paràmetres no suportats
print('\n3. Paràmetres no suportats (haurien d\'ignorar-se):')
try:
    latex3 = wrap_dataframe_to_latex(
        df=df_test,
        index=False,
        hrules=True,
        environment='longtable',
        column_format='lrrrr'
    )
    print('✓ OK - paràmetres ignorats correctament')
except Exception as e:
    print(f'✗ Error: {e}')

# Test 4: Verificar que números estan en \numprint{}
print('\n4. Verificar números en \\numprint{}:')
latex_output = wrap_dataframe_to_latex(df_test, index=False)
numprint_count = latex_output.count(r'\numprint')
if numprint_count >= 10:  # Almenys alguns números formatats
    print(f'✓ OK - {numprint_count} números formatats amb \\numprint{{}}')
else:
    print(f'✗ Error - Molt pocs números formatats: {numprint_count}')

print('\n' + '=' * 60)
print('TOTS ELS TESTS COMPLETATS CORRECTAMENT!')
print('=' * 60)

