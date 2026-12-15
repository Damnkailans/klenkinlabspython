# Задача 7. Dask: работа с данными больше памяти
import dask.dataframe as dd
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from common import OUT, peak_memory_mb, timed

PARQUET_PATH = OUT / "dask_5m.parquet"
N = 5_000_000


def ensure_big_parquet(n: int = N, seed: int = 7) -> None:
    if PARQUET_PATH.exists():
        return
    rng = np.random.default_rng(seed)
    table = pa.table({
        "id": pa.array(np.arange(1, n + 1, dtype=np.int64)),
        "category": pa.array(rng.choice(["electronics", "clothes", "food", "books", "sport"], size=n)),
        "region": pa.array(rng.choice(["North", "South", "West", "East"], size=n)),
        "amount": pa.array(np.round(rng.uniform(50.0, 1500.0, size=n), 2)),
        "quantity": pa.array(rng.integers(1, 10, size=n, dtype=np.int32)),
    })
    pq.write_table(table, PARQUET_PATH, row_group_size=625_000)


if __name__ == "__main__":
    # 7.1 Создаём большой Parquet-файл (5 000 000 строк)
    ensure_big_parquet()
    size_mb = PARQUET_PATH.stat().st_size / 1024 ** 2
    print(f"7.1 Файл {PARQUET_PATH.name}: {N:,} строк, {size_mb:.1f} МБ\n")

    # 7.2 Загрузка через Dask DataFrame с разбиением на партиции
    ddf = dd.read_parquet(PARQUET_PATH, split_row_groups=True)
    print(f"7.2 Dask DataFrame загружен, партиций: {ddf.npartitions}\n")

    # 7.3 Ленивая фильтрация и группировка
    def build_dask_graph():
        filtered = ddf[ddf["amount"] > 500]
        return filtered.groupby("category")["amount"].agg(["count", "sum", "mean"])

    lazy_result, t_graph = timed(build_dask_graph)
    print(f"7.3 Ленивый объект: {type(lazy_result).__name__}, граф построен за {t_graph:.5f} с")

    def run_dask():
        return dd.read_parquet(PARQUET_PATH, split_row_groups=True).pipe(
            lambda d: d[d["amount"] > 500].groupby("category")["amount"].agg(["count", "sum", "mean"]).compute()
        )

    def run_pandas():
        df = pd.read_parquet(PARQUET_PATH)
        return df[df["amount"] > 500].groupby("category")["amount"].agg(["count", "sum", "mean"])

    # 7.4 Сравнение времени и памяти в pandas и Dask
    res_dask, t_dask = timed(run_dask)
    res_pd, t_pd = timed(run_pandas)
    _, mem_dask = peak_memory_mb(run_dask)
    _, mem_pd = peak_memory_mb(run_pandas)

    print("\nРезультат агрегации (amount > 500):")
    print(res_dask.sort_index().round(2), "\n")

    print("7.4 Сравнение pandas vs Dask:")
    print(f"  pandas: {t_pd:.3f} с, пик Python-памяти {mem_pd:7.1f} МБ")
    print(f"  Dask:   {t_dask:.3f} с, пик Python-памяти {mem_dask:7.1f} МБ")
    same = np.allclose(res_pd.sort_index().values, res_dask.sort_index().values)
    print(f"  Результаты совпадают: {same}")
