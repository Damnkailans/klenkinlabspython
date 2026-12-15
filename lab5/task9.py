# Задача 9. Комплексный сценарий: Arrow + Dask + оптимизация
import dask.dataframe as dd
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from common import OUT, peak_memory_mb, timed

PARQUET_PATH = OUT / "complex_arrow_4m.parquet"
N = 4_000_000


def ensure_complex_parquet(n: int = N, seed: int = 99) -> None:
    if PARQUET_PATH.exists():
        return
    rng = np.random.default_rng(seed)
    start = np.datetime64("2023-01-01")
    table = pa.table({
        "id": pa.array(np.arange(1, n + 1, dtype=np.int64), type=pa.int64()),
        "city": pa.array(rng.choice(["Moscow", "Kazan", "Sochi", "Novosibirsk", "Perm"], size=n), type=pa.string()),
        "category": pa.array(rng.choice(["tech", "home", "food", "auto"], size=n), type=pa.string()),
        "status": pa.array(rng.choice(["completed", "pending", "cancelled"], size=n, p=[0.7, 0.2, 0.1]), type=pa.string()),
        "amount": pa.array(np.round(rng.uniform(10.0, 1000.0, size=n), 2), type=pa.float64()),
        "created_at": pa.array(start + rng.integers(0, 730, size=n), type=pa.date32()),
    })
    pq.write_table(table, PARQUET_PATH, row_group_size=500_000)


def run_numpy_pandas():
    df = pd.read_parquet(PARQUET_PATH, dtype_backend="numpy_nullable")
    for col in ("city", "category", "status"):
        df[col] = df[col].astype("object")
    filtered = df[(df["amount"] > 200) & (df["status"] == "completed")]
    return filtered.groupby(["city", "category"])["amount"].agg(["count", "sum", "mean"])


def run_arrow_pandas():
    df = pd.read_parquet(PARQUET_PATH, dtype_backend="pyarrow")
    filtered = df[(df["amount"] > 200) & (df["status"] == "completed")]
    return filtered.groupby(["city", "category"])["amount"].agg(["count", "sum", "mean"])


def run_arrow_dask():
    ddf = dd.read_parquet(PARQUET_PATH, dtype_backend="pyarrow", split_row_groups=True)
    filtered = ddf[(ddf["amount"] > 200) & (ddf["status"] == "completed")]
    return filtered.groupby(["city", "category"])["amount"].agg(["count", "sum", "mean"]).compute()


if __name__ == "__main__":
    # 9.1 Создаём большой Parquet-файл с Arrow-типами
    ensure_complex_parquet()
    size_mb = PARQUET_PATH.stat().st_size / 1024 ** 2
    print(f"9.1 Файл {PARQUET_PATH.name}: {N:,} строк, {size_mb:.1f} МБ\n")

    # 9.2 Проверяем загрузку через Dask с dtype_backend="pyarrow"
    ddf_check = dd.read_parquet(PARQUET_PATH, dtype_backend="pyarrow", split_row_groups=True)
    print(f"9.2 Dask с dtype_backend='pyarrow' (партиций: {ddf_check.npartitions}):")
    print(ddf_check.dtypes, "\n")

    # 9.3-9.4 Выполнение цепочки (фильтрация -> группировка -> агрегация) и сравнение 3 вариантов
    res_np, t_np = timed(run_numpy_pandas)
    res_pa, t_pa = timed(run_arrow_pandas)
    res_dask, t_dask = timed(run_arrow_dask)

    _, mem_np = peak_memory_mb(run_numpy_pandas)
    _, mem_pa = peak_memory_mb(run_arrow_pandas)
    _, mem_dask = peak_memory_mb(run_arrow_dask)

    summary = pd.DataFrame([
        {"Вариант": "pandas (NumPy-backed)", "Время (с)": round(t_np, 3), "Пик Python-памяти (МБ)": round(mem_np, 1)},
        {"Вариант": "pandas (Arrow-типы)", "Время (с)": round(t_pa, 3), "Пик Python-памяти (МБ)": round(mem_pa, 1)},
        {"Вариант": "Dask (Arrow-типы)", "Время (с)": round(t_dask, 3), "Пик Python-памяти (МБ)": round(mem_dask, 1)},
    ])
    print("9.4 Сравнение трёх подходов (фильтрация -> группировка -> агрегация):")
    print(summary.to_string(index=False), "\n")

    print("Итоговая агрегация (первые 8 групп):")
    print(res_dask.sort_index().head(8).round(2), "\n")

    same_pa = np.allclose(res_np.sort_index().to_numpy(dtype=float), res_pa.sort_index().to_numpy(dtype=float))
    same_dask = np.allclose(res_np.sort_index().to_numpy(dtype=float), res_dask.sort_index().to_numpy(dtype=float))
    print(f"Результаты совпадают (pandas Arrow == NumPy): {same_pa}")
    print(f"Результаты совпадают (Dask Arrow == NumPy):   {same_dask}")
