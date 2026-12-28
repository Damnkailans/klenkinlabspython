# Задача 5 (слайд 11). Глобальная оптимизация: функция Растригина (differential_evolution vs minimize)
import numpy as np
from scipy.optimize import differential_evolution, minimize


def rastrigin(x: np.ndarray) -> float:
    return float(np.sum(x ** 2 - 10.0 * np.cos(2.0 * np.pi * x) + 10.0))


if __name__ == "__main__":
    dim = 5
    bounds = [(-5.12, 5.12)] * dim

    res_de = differential_evolution(rastrigin, bounds=bounds, seed=42, tol=1e-8)

    rng = np.random.default_rng(42)
    x0 = rng.uniform(-5.12, 5.12, size=dim)
    res_local = minimize(rastrigin, x0, method="L-BFGS-B", bounds=bounds)

    print("Функция Растригина (D=5), истинный глобальный минимум: x = [0, 0, 0, 0, 0], f = 0\n")
    print("1) Глобальный поиск (differential_evolution):")
    print(f"   success = {res_de.success}, nfev = {res_de.nfev}")
    print(f"   x* = {np.round(res_de.x, 6)}")
    print(f"   f(x*) = {res_de.fun:.8f}\n")

    print("2) Локальный поиск (minimize, L-BFGS-B):")
    print(f"   x0 = {np.round(x0, 4)} (f(x0) = {rastrigin(x0):.4f})")
    print(f"   success = {res_local.success}, nfev = {res_local.nfev}")
    print(f"   x* = {np.round(res_local.x, 6)}")
    print(f"   f(x*) = {res_local.fun:.6f}  <- застрял в локальном минимуме")
