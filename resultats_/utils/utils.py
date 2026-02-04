import numpy as np
import pandas as pd
from scipy.stats import mode, skew, kurtosis


def normalitza(data):
    cols = [str(x) for x in range(1, 11)]
    data[cols] = data[cols].map(
        lambda x: 0 if int(x) < 2 else 1)  # 0 si és menor que 2, 1 si és major o igual a 2
    return data


def expand_pattern(df):
    pattern_matrix = np.zeros((len(df), 10), dtype=int)
    for i, pattern in enumerate(df['patró']):
        for j, char in enumerate(pattern):
            if char == '1':
                pattern_matrix[i, j] = 1
    pattern_df = pd.DataFrame(pattern_matrix, columns=[f'{k + 1}' for k in range(10)])
    return pd.concat([df.reset_index(drop=True), pattern_df], axis=1)




