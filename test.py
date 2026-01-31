import pandas as pd
import numpy as np
import itertools
from typing import Optional, Union, Sequence, Dict

# ==========================================
# HELPERS
# ==========================================

def calculate_share(values):
    total = np.sum(values)
    if total == 0:
        return np.zeros_like(values, dtype=float)
    return values / total


# ==========================================
# INDEX CALCULATIONS
# ==========================================

def calc_copeland(matrix: Union[np.ndarray, pd.DataFrame],
                  names: Optional[Sequence[str]] = None) -> Union[np.ndarray, Dict[str, float]]:
    """
    Copeland = сумма входящих весов (сумма по столбцам).
    Работает с numpy и pandas, игнорирует NaN (используем nansum),
    возвращает numpy-массив (или словарь при передаче names).
    """
    # Приводим к numpy-массиву float
    arr = np.asarray(matrix, dtype=float)

    # Проверка измерений
    if arr.ndim != 2:
        raise ValueError(f"Ожидается 2D матрица, получено arr.ndim={arr.ndim}")

    # Сумма по столбцам, игнорируя NaN
    col_sums = np.nansum(arr, axis=0)

    # Округлим до 1 знака, привести к обычным float
    col_sums = np.round(col_sums, 1).astype(float)

    # Если переданы имена — вернём словарь в том же порядке
    if names is not None:
        if len(names) != col_sums.shape[0]:
            raise ValueError("Длина names должна совпадать с числом столбцов матрицы")
        return dict(zip(names, col_sums.tolist()))

    return col_sums


def calc_bi(matrix_np, quotas, k):
    """
    Bundle Index:
    Простые комбинации — без pandas
    """
    n = matrix_np.shape[0]
    res = np.zeros(n, dtype=int)

    for j in range(n):
        weights = matrix_np[:, j]
        weights = weights[weights > 0]  # входящие положительные

        m = len(weights)
        limit_k = min(k, m)
        quota = quotas[j]

        score = 0
        for r in range(1, limit_k + 1):
            for combo in itertools.combinations(weights, r):
                if sum(combo) >= quota:
                    score += 1

        res[j] = score

    return res


def calc_pi(matrix_np, quotas, k):
    """
    Pivotal Index: проверяем участников,
    которые делают набор критичным
    """
    n = matrix_np.shape[0]
    res = np.zeros(n, dtype=int)

    for target in range(n):
        weights = np.delete(matrix_np[:, target], target)  # исключаем себя
        weights = weights[weights > 0]  # только входящие положительные

        m = len(weights)
        if m == 0:
            continue

        limit_k = min(k, m)
        quota = quotas[target]

        piv_count = 0

        for r in range(1, limit_k + 1):
            for combo in itertools.combinations(weights, r):
                s = sum(combo)
                if s >= quota:
                    for w in combo:
                        if s - w < quota:
                            piv_count += 1

        res[target] = piv_count

    return res


# ==========================================
# LOAD / SAVE
# ==========================================

def load_data(filepath):
    df = pd.read_excel(filepath, header=None)

    n_vertices = int(df.iloc[0, 1])
    k = int(df.iloc[1, 3])

    quotas = df.iloc[1, 5: 5 + n_vertices].astype(float).values
    names = df.iloc[2, 1:1 + n_vertices].tolist()

    matrix_np = df.iloc[3:3 + n_vertices, 1:1 + n_vertices].astype(float).values
    matrix_np = np.round(matrix_np, 1)

    return df, n_vertices, k, quotas, matrix_np, names


def save_results(original_df, filename, names, result_data):
    df_out = original_df.copy()
    start_col = df_out.shape[1]

    header_row = 2
    data_start = 3
    n = len(names)

    for idx, (header, arr) in enumerate(result_data.items()):
        col = [None] * df_out.shape[0]
        col[header_row] = header

        for i in range(n):
            col[data_start + i] = arr[i]

        df_out[start_col + idx] = col

    if not filename.endswith('.xlsx'):
        filename += '.xlsx'

    df_out.to_excel(filename, index=False, header=False)
    print(f">>> Saved: {filename}")


# ==========================================
# MAIN
# ==========================================

def main():
    input_file = r'C:\Users\user\Desktop\CW_Script\Example17.xlsx'
    output_file = r'test2'

    df, n, k, quotas, matrix_np, names = load_data(input_file)

    copeland = calc_copeland(matrix_np)
    bi = calc_bi(matrix_np, quotas, k)
    pi = calc_pi(matrix_np, quotas, k)

    results = {
        "Copeland I": copeland,
        "BI index": bi,
        "PI index": pi,
        "Copeland I share": calculate_share(copeland),
        "BI index share": calculate_share(bi),
        "PI index share": calculate_share(pi)
    }

    save_results(df, output_file, names, results)


if __name__ == "__main__":
    main()
