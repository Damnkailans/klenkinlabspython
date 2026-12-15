"""Общие утилиты для лабораторной работы 5: папка вывода, замеры времени и памяти."""
import time
import tracemalloc
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)


def best_time(func, repeat: int = 3) -> float:
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return min(times)


def timed(func):
    t0 = time.perf_counter()
    result = func()
    return result, time.perf_counter() - t0


def peak_memory_mb(func):
    tracemalloc.start()
    try:
        result = func()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, peak / 1024 ** 2
