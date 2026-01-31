import pandas as pd
import numpy as np
from itertools import combinations

input_path = r'C:\Users\user\Desktop\CW_Script\Example17.xlsx'

def get_copeland_indices(matrix, vertices):
    copeland_values = np.sum(matrix, axis=0).astype(np.float64)
    copeland_dict = {vertex: value for vertex, value in zip(vertices, copeland_values)} # ключ словаря = имя вершины
    return copeland_dict

def analyze_critical_groups(values, quota, max_group_size):
    num_critical_groups = np.float64(0)
    num_pivotal_vertices = np.float64(0)

    n = len(values)
    max_group_size = min(max_group_size, n)

    for s in range(1, max_group_size + 1):
        for group_indices in combinations(range(n), s):
            group_sum = np.sum(values[list(group_indices)], dtype=np.float64)
            if group_sum >= quota:
                # критическая группа
                num_critical_groups += np.float64(1)
                # проверка пивотных вершин
                for j in group_indices:
                    if (group_sum - values[j]) < quota:
                        num_pivotal_vertices += np.float64(1)
    return num_critical_groups, num_pivotal_vertices

# def get_bundle_indices(matrix, vertices, quotas, subset_size):
#     n = matrix.shape[1]
#     bundle_indices = {}
#
#     for i in range(n):
#         vertex_name = vertices[i]  # ключ словаря = имя вершины
#         col = matrix[:, i]
#         influencers = np.nonzero(col)[0]
#         values = col[influencers]
#
#         if len(influencers) == 0:
#             bundle_indices[vertex_name] = 0
#             continue
#
#         BI = 0
#         max_group_size = min(subset_size, len(influencers))
#         for s in range(1, max_group_size + 1):
#             for group_indices in combinations(range(len(influencers)), s):
#                 sum_weight = sum(values[j] for j in group_indices)
#                 if sum_weight >= quotas[i]:
#                     BI += 1
#         bundle_indices[vertex_name] = BI
#
#     return bundle_indices

def get_bundle_indices(matrix, vertices, quotas, subset_size):
    bundle_indices = {}
    for i, vertex_name in enumerate(vertices):
        col = matrix[:, i]
        influencers = np.nonzero(col)[0]
        values = col[influencers].astype(np.float64)

        if len(values) == 0:
            bundle_indices[vertex_name] = np.float64(0)
            continue

        num_critical_groups, _ = analyze_critical_groups(values, quotas[i], subset_size)
        bundle_indices[vertex_name] = num_critical_groups

    return bundle_indices


def get_pivotal_indices(matrix, vertices, quotas, subset_size):
    pivotal_indices = {}
    for i, vertex_name in enumerate(vertices):
        col = matrix[:, i]
        influencers = np.nonzero(col)[0]
        values = col[influencers].astype(np.float64)

        if len(values) == 0:
            pivotal_indices[vertex_name] = np.float64(0)
            continue

        _, num_pivotal_vertices = analyze_critical_groups(values, quotas[i], subset_size)
        pivotal_indices[vertex_name] = num_pivotal_vertices

    return pivotal_indices


def get_indices_shares(indices):
    indices_sum = np.sum(indices).astype(np.float64)
    shares = indices / indices_sum
    return shares

def main():
    df = pd.read_excel(input_path, header=None)

    vertices_number = df.iloc[0, 1]     # 1 строка 2 столбец
    vertices = df.iloc[2, 1 : 1 + vertices_number].tolist()
    subset_size = df.iloc[1, 3]         # 2 строка 4 столбец
    quotas = df.iloc[1, 5 : 5 + vertices_number].to_numpy(dtype=np.float64) # 2 строка 6 столбец и следующие vertices_number штук правее

    row_start = 3
    row_end = row_start + vertices_number
    col_start = 1
    col_end = col_start + vertices_number
    matrix = df.iloc[row_start:row_end, col_start:col_end].to_numpy(dtype=np.float64)
    matrix = np.nan_to_num(matrix, nan=0) # заполняем пустые ячейки нулями

    # Считаем индексы
    copeland_indices_dict = get_copeland_indices(matrix, vertices)
    copeland_indices = np.array(list(copeland_indices_dict.values()), dtype=np.float64)
    print(f"Copeland in index: {" ".join(map(str,copeland_indices))}")

    bundle_indices_dict = get_bundle_indices(matrix, vertices, quotas, subset_size)
    bundle_indices = np.array(list(bundle_indices_dict.values()), dtype=np.float64)
    print(f"BI in index: {" ".join(map(str, bundle_indices))}")

    pivotal_indices_dict = get_pivotal_indices(matrix, vertices, quotas, subset_size)
    pivotal_indices = np.array(list(pivotal_indices_dict.values()), dtype=np.float64)
    print(f"PI in index: {" ".join(map(str, pivotal_indices))}")

    # Считаем доли индексов
    copeland_indices_shares = get_indices_shares(copeland_indices)
    print(f"Copeland in index shares: {" ".join(map(str, copeland_indices_shares))}")

    bundle_indices_shares = get_indices_shares(bundle_indices)
    print(f"BI shares: {" ".join(map(str, bundle_indices_shares))}")

    pivotal_indices_shares = get_indices_shares(pivotal_indices)
    print(f"PI shares: {" ".join(map(str, pivotal_indices_shares))}")



if __name__ == '__main__':
    main()

