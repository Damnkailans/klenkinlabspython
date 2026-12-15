# Задача 6. Parquet и Arrow Dataset: партиционирование и pushdown-фильтрация
import shutil

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

from common import OUT

SALES_DIR = OUT / "sales_parquet"
N = 300_000


def generate_sales_df(n: int = N, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = np.datetime64("2023-01-01")
    end = np.datetime64("2025-01-01")
    days = (end - start).astype(int)

    return pd.DataFrame({
        "order_id": np.arange(1, n + 1, dtype=np.int64),
        "region": rng.choice(["North", "South", "West", "East"], size=n),
        "order_date": pd.to_datetime(start + rng.integers(0, days, size=n)),
        "amount": np.round(rng.uniform(10.0, 1000.0, size=n), 2),
        "customer": [f"cust_{i}" for i in rng.integers(1, 50_001, size=n)],
    })


if __name__ == "__main__":
    # 6.1-6.2 Генерация 300 000 строк и добавление столбца year
    df = generate_sales_df()
    df["year"] = df["order_date"].dt.year
    print(f"6.1-6.2 Сгенерировано {len(df):,} строк. Столбцы: {list(df.columns)}\n")

    # 6.3 Сохранение в партиционированный Parquet-датасет по region и year
    shutil.rmtree(SALES_DIR, ignore_errors=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_to_dataset(table, root_path=SALES_DIR, partition_cols=["region", "year"])
    print(f"6.3 Датасет записан в {SALES_DIR}\n")

    # 6.4 Чтение с pushdown-фильтрацией двумя способами
    df_pd = pd.read_parquet(
        SALES_DIR,
        filters=[("region", "==", "North"), ("amount", ">", 500)],
    )

    dataset = ds.dataset(SALES_DIR, partitioning="hive")
    all_fragments = list(dataset.get_fragments())
    north_fragments = list(dataset.get_fragments(filter=ds.field("region") == "North"))

    filtered_table = dataset.to_table(
        filter=(ds.field("region") == "North") & (ds.field("amount") > 500)
    )
    df_ds = filtered_table.to_pandas(types_mapper=pd.ArrowDtype)

    # 6.5 Фрагменты до и после фильтрации по region + типы Arrow Dataset
    print("6.5 Arrow Dataset — partition pruning:")
    print(f"  Всего фрагментов (паркет-файлов):    {len(all_fragments)}")
    print(f"  Фрагментов при region == 'North':    {len(north_fragments)}\n")
    print("Типы после to_pandas(types_mapper=pd.ArrowDtype):")
    print(df_ds.dtypes, "\n")

    # 6.6 Сравнение количества строк двумя способами
    print("6.6 Сравнение результатов:")
    print(f"  pd.read_parquet(..., filters=...): {len(df_pd):,} строк")
    print(f"  pyarrow.dataset.dataset(...):      {len(df_ds):,} строк")
    print(f"  Количество строк совпадает:        {len(df_pd) == len(df_ds)}")
