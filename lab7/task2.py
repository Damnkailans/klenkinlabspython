# Задача 2. Целочисленное программирование — задача о рюкзаке (scipy.optimize.milp)
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

weights = np.array([20, 30, 40, 25, 15, 35, 10, 45, 50, 20], dtype=float)
values = np.array([40, 60, 70, 50, 30, 65, 20, 80, 90, 35], dtype=float)
capacity = 100.0

if __name__ == "__main__":
    # Максимизация суммарной ценности -> минимизация -values
    c = -values
    integrality = np.ones(len(weights))
    bounds = Bounds(lb=0, ub=1)
    constraints = LinearConstraint(A=weights.reshape(1, -1), lb=-np.inf, ub=capacity)

    res = milp(c=c, integrality=integrality, bounds=bounds, constraints=constraints)

    print(f"Статус: {res.message} (success={res.success})")
    if res.success:
        chosen = np.round(res.x).astype(int)
        total_weight = float(weights @ chosen)
        total_value = float(values @ chosen)

        print(f"\nБинарный вектор x: {chosen.tolist()}")
        print("Выбранные предметы:")
        for idx in np.where(chosen == 1)[0]:
            print(f"  Предмет #{idx + 1}: вес = {weights[idx]:.0f} кг, ценность = {values[idx]:.0f}")

        print(f"\nСуммарный вес:      {total_weight:.0f} / {capacity:.0f} кг")
        print(f"Суммарная ценность: {total_value:.0f}")
