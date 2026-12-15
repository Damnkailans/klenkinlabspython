"""Общие вещи для всех заданий: папка вывода, тестовые данные, замеры времени и памяти."""
import time
import tracemalloc
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).parent
OUT = BASE / "output"          # сюда падают все созданные БД, parquet и xlsx
OUT.mkdir(exist_ok=True)


def sqlite_url(path: Path) -> str:
    """URL для SQLAlchemy. as_posix() даёт слэши вперёд - так работает и на Windows."""
    return f"sqlite:///{Path(path).as_posix()}"


def make_df(n: int = 200_000, seed: int = 42) -> pd.DataFrame:
    """Тестовый DataFrame (id, user_id, category, amount, created_at) для задач 6 и 8.
    seed фиксирует случайность, поэтому в задачах 6 и 8 данные одинаковые."""
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2024-01-01")
    return pd.DataFrame({
        "id": np.arange(1, n + 1),
        "user_id": rng.integers(1, 50_001, n),
        "category": rng.choice(["books", "games", "music", "sport", "food"], n),
        "amount": rng.normal(100, 30, n).round(2),
        "created_at": start + pd.to_timedelta(rng.integers(0, 365, n), unit="D"),
    })


def best_time(func, repeat: int = 3) -> float:
    """Лучшее время из нескольких запусков (первый запуск часто медленнее из-за кеша диска)."""
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return min(times)


def timed(func):
    """Один запуск: (результат, секунды). Для операций, которые нельзя повторять (запись в БД)."""
    t0 = time.perf_counter()
    result = func()
    return result, time.perf_counter() - t0


def peak_memory_mb(func):
    """Запускает func() и возвращает (результат, пик памяти в МБ).
    tracemalloc следит за Python-памятью (включая numpy) - работает одинаково на Windows/Linux."""
    tracemalloc.start()
    try:
        result = func()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, peak / 1024 ** 2
