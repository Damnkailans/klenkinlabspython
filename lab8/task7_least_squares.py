# Задача 7 (слайд 15). Подбор параметров нелинейной модели (scipy.optimize.least_squares)
import numpy as np
from scipy.optimize import least_squares

A_TRUE, B_TRUE, C_TRUE = 1.5, 2.0, -0.3


def model(t: np.ndarray, a: float, b: float, c: float) -> np.ndarray:
    return a + b * np.exp(c * t)


def residuals(params: np.ndarray, t: np.ndarray, y: np.ndarray) -> np.ndarray:
    return model(t, params[0], params[1], params[2]) - y


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    t = np.linspace(0.0, 5.0, 60)
    y_clean = model(t, A_TRUE, B_TRUE, C_TRUE)
    y_noisy = y_clean + rng.normal(0.0, 0.2, size=len(t))

    x0 = np.array([1.0, 1.0, -0.1])
    res = least_squares(residuals, x0, args=(t, y_noisy))

    a_hat, b_hat, c_hat = res.x
    rmse = float(np.sqrt(np.mean(res.fun ** 2)))

    print(f"Статус: {res.message} (success={res.success})\n")
    print("Параметры модели y = a + b * exp(c * t):")
    print(f"  a: истинное = {A_TRUE:6.3f}, оценка = {a_hat:6.4f}")
    print(f"  b: истинное = {B_TRUE:6.3f}, оценка = {b_hat:6.4f}")
    print(f"  c: истинное = {C_TRUE:6.3f}, оценка = {c_hat:6.4f}")
    print(f"\nRMSE остатков: {rmse:.4f} (теоретический шум sigma = 0.2000)")
