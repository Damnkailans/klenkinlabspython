# Задача 8 (слайд 17). Транспортная задача (scipy.optimize.linprog)
import numpy as np
from scipy.optimize import linprog

supply = np.array([100, 150, 100], dtype=float)
demand = np.array([80, 90, 100, 80], dtype=float)
cost = np.array([
    [4, 8, 6, 5],
    [3, 7, 5, 6],
    [5, 9, 4, 7],
], dtype=float)

if __name__ == "__main__":
    n_sup, n_dem = cost.shape
    c = cost.ravel()

    A_ub = np.zeros((n_sup, n_sup * n_dem))
    for i in range(n_sup):
        A_ub[i, i * n_dem:(i + 1) * n_dem] = 1.0

    A_eq = np.zeros((n_dem, n_sup * n_dem))
    for j in range(n_dem):
        A_eq[j, j::n_dem] = 1.0

    res = linprog(
        c,
        A_ub=A_ub,
        b_ub=supply,
        A_eq=A_eq,
        b_eq=demand,
        bounds=(0, None),
        method="highs",
    )

    print(f"Статус: {res.message} (success={res.success})")
    if res.success:
        plan = np.round(res.x.reshape(n_sup, n_dem), 4)
        print("\nОптимальный план перевозок (строки: A, B, C; столбцы: 1, 2, 3, 4):")
        print(plan)
        print(f"\nМинимальные затраты: {res.fun:.2f}")
        print(f"Отгружено по поставщикам: {plan.sum(axis=1)} (запасы: {supply})")
        print(f"Получено потребителями:   {plan.sum(axis=0)} (спрос:  {demand})")
