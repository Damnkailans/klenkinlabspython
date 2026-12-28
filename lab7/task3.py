# Задача 3. Нелинейная оптимизация с ограничениями — портфель Марковица (SLSQP)
import numpy as np
from scipy.optimize import minimize

mu = np.array([0.10, 0.12, 0.15])
sigma = np.array([
    [0.04, 0.01, 0.00],
    [0.01, 0.09, 0.02],
    [0.00, 0.02, 0.16],
])
target_return = 0.12


def portfolio_variance(w: np.ndarray) -> float:
    return float(w @ sigma @ w)


def portfolio_variance_grad(w: np.ndarray) -> np.ndarray:
    return 2.0 * (sigma @ w)


if __name__ == "__main__":
    w0 = np.full(len(mu), 1.0 / len(mu))
    bounds = [(0.0, 1.0)] * len(mu)
    constraints = [
        {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        {"type": "ineq", "fun": lambda w: float(mu @ w) - target_return},
    ]

    res = minimize(
        portfolio_variance,
        w0,
        jac=portfolio_variance_grad,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12},
    )

    print(f"Статус: {res.message} (success={res.success})")
    if res.success:
        w = res.x
        var = portfolio_variance(w)
        std = np.sqrt(var)
        ret = float(mu @ w)

        print("\nОптимальные веса портфеля:")
        for i, wi in enumerate(w, start=1):
            print(f"  w{i} = {wi:.6f} ({wi * 100:.2f}%)")

        print(f"\nМинимальная дисперсия (w^T Σ w): {var:.6f}")
        print(f"Стандартное отклонение (риск):   {std:.6f} ({std * 100:.2f}%)")
        print(f"Ожидаемая доходность (μ^T w):    {ret:.6f} ({ret * 100:.2f}%)")
        print(f"Сумма весов:                     {np.sum(w):.6f}")
