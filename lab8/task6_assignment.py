# Задача 6 (слайд 13). Задача о назначениях (scipy.optimize.linear_sum_assignment)
import numpy as np
from scipy.optimize import linear_sum_assignment

styles = ["Баттерфляй", "Брасс", "Кроль", "На спине"]
students = ["A", "B", "C", "D", "E"]

cost_matrix = np.array([
    [43.5, 45.5, 43.4, 46.5, 46.3],
    [47.1, 42.1, 39.1, 44.1, 47.8],
    [48.4, 49.6, 42.1, 44.5, 50.4],
    [38.2, 36.8, 43.2, 41.2, 37.2],
])


def greedy_assignment(matrix: np.ndarray):
    used_cols = set()
    pairs = []
    total = 0.0
    for r in range(matrix.shape[0]):
        best_c = min((c for c in range(matrix.shape[1]) if c not in used_cols), key=lambda c: matrix[r, c])
        used_cols.add(best_c)
        pairs.append((r, best_c))
        total += matrix[r, best_c]
    return pairs, total


if __name__ == "__main__":
    row_ind, col_ind = linear_sum_assignment(cost_matrix)
    opt_total = float(cost_matrix[row_ind, col_ind].sum())

    print("Оптимальное распределение (linear_sum_assignment):")
    for r, c in zip(row_ind, col_ind):
        print(f"  {styles[r]:<12} -> Студент {students[c]} ({cost_matrix[r, c]:.1f} с)")
    print(f"Суммарное время (оптимум): {opt_total:.1f} с\n")

    greedy_pairs, greedy_total = greedy_assignment(cost_matrix)
    print("Жадный выбор (по очереди для каждого стиля):")
    for r, c in greedy_pairs:
        print(f"  {styles[r]:<12} -> Студент {students[c]} ({cost_matrix[r, c]:.1f} с)")
    print(f"Суммарное время (жадный):  {greedy_total:.1f} с")
    print(f"Разница: +{greedy_total - opt_total:.1f} с (жадный выбор не оптимален)")
