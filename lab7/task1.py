# Задача 1. Линейное программирование (scipy.optimize.linprog)
import numpy as np
from scipy.optimize import linprog

# Максимизируем 29*x1 + 45*x2 + 0*x3 + 0*x4 -> минимизируем со знаком минус
c = [-29, -45, 0, 0]

# Ограничение-неравенство: x1 - x2 - 3*x3 <= 5
A_ub = [[1, -1, -3, 0]]
b_ub = [5]

# Ограничения-равенства:
# 2*x1 + 8*x2 + x3 = 60
# 4*x1 + 4*x2 + x4 = 60
A_eq = [
    [2, 8, 1, 0],
    [4, 4, 0, 1],
]
b_eq = [60, 60]

# Границы переменных: 0 <= x1, 0 <= x2 <= 5, 0 <= x3 <= 0.5, -3 <= x4
bounds = [
    (0, None),
    (0, 5),
    (0, 0.5),
    (-3, None),
]

if __name__ == "__main__":
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")

    print(f"Статус: {res.message} (success={res.success})")
    if res.success:
        x1, x2, x3, x4 = res.x
        max_profit = -res.fun
        print("\nОптимальный план:")
        print(f"  x1 = {x1:.6f}")
        print(f"  x2 = {x2:.6f}")
        print(f"  x3 = {x3:.6f}")
        print(f"  x4 = {x4:.6f}")
        print(f"\nМаксимальная прибыль: {max_profit:.4f} ден. ед.")

        print("\nПроверка ограничений:")
        print(f"  x1 - x2 - 3*x3 = {x1 - x2 - 3 * x3:.6f} <= 5")
        print(f"  2*x1 + 8*x2 + x3 = {2 * x1 + 8 * x2 + x3:.6f} == 60")
        print(f"  4*x1 + 4*x2 + x4 = {4 * x1 + 4 * x2 + x4:.6f} == 60")
