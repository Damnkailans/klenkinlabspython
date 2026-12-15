# Задача 4. Чтение данных с PyArrow-бэкендом и оценка памяти
import string

import numpy as np
import pandas as pd

from common import OUT

CSV_PATH = OUT / "lab_data.csv"
N = 200_000


def generate_lab_df(n: int = N, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    letters = np.array(list(string.ascii_lowercase))
    pool = "".join(rng.choice(letters, size=n + 60))
    lengths = rng.integers(20, 51, size=n)
    starts = rng.integers(0, n, size=n)
    is_null = rng.random(size=n) < 0.15

    descriptions = [
        None if null else pool[s:s + ln]
        for s, ln, null in zip(starts, lengths, is_null)
    ]

    return pd.DataFrame({
        "id": np.arange(1, n + 1, dtype=np.int64),
        "category": rng.choice(["A", "B", "C", "D"], size=n),
        "description": descriptions,
        "value": rng.normal(10.0, 50.0, size=n).round(2),
    })


def ensure_csv() -> None:
    if not CSV_PATH.exists():
        df = generate_lab_df()
        df.to_csv(CSV_PATH, index=False)


if __name__ == "__main__":
    # 4.1-4.2 Генерация 200 000 строк и сохранение в lab_data.csv
    df_gen = generate_lab_df()
    df_gen.to_csv(CSV_PATH, index=False)
    print(f"4.1-4.2 Сохранено в {CSV_PATH} ({CSV_PATH.stat().st_size / 1024**2:.2f} МБ, {len(df_gen):,} строк)\n")

    # 4.3 Чтение стандартно и с PyArrow-бэкендом
    df_std = pd.read_csv(CSV_PATH)
    df_pa = pd.read_csv(CSV_PATH, dtype_backend="pyarrow")

    mem_std = df_std.memory_usage(deep=True).sum() / 1024 ** 2
    mem_pa = df_pa.memory_usage(deep=True).sum() / 1024 ** 2

    print("4.3 Стандартное чтение pd.read_csv():")
    print(df_std.dtypes)
    print(f"Суммарная глубокая память: {mem_std:.2f} МБ\n")

    print("Чтение с PyArrow-бэкендом pd.read_csv(..., dtype_backend='pyarrow'):")
    print(df_pa.dtypes)
    print(f"Суммарная глубокая память: {mem_pa:.2f} МБ\n")

    print(f"Разница по памяти: {mem_std - mem_pa:.2f} МБ (PyArrow занимает {mem_pa / mem_std * 100:.1f}% от стандартного)")
