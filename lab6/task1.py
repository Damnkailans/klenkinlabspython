# Задача 1. Подготовка единого датасета для всех заданий
import numpy as np
import pandas as pd

from common import OUT

DATA_PATH = OUT / "marketing_data.parquet"

CHANNELS = ["organic", "ads", "email", "social"]
REGIONS = ["North", "South", "East", "West"]


def create_dataset(n_days: int = 182, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=n_days, freq="D")

    channel_users = {"organic": 1200, "ads": 1600, "email": 700, "social": 950}
    channel_conv = {"organic": 4.2, "ads": 2.8, "email": 5.1, "social": 2.2}
    region_mult = {"North": 1.15, "South": 0.95, "East": 1.05, "West": 1.25}

    rows = []
    for i, dt in enumerate(dates):
        trend = 1.0 + 0.0015 * i
        season = 1.0 + 0.12 * np.sin(2 * np.pi * i / 7)
        for ch in CHANNELS:
            reg = REGIONS[(i + CHANNELS.index(ch)) % len(REGIONS)]
            users = int(rng.normal(channel_users[ch] * trend * season, 140))
            users = max(users, 150)

            conv = float(np.clip(rng.normal(channel_conv[ch], 0.65), 0.5, 9.5))
            avg_check = rng.normal(24.0, 2.5) * region_mult[reg]
            revenue = round(users * (conv / 100.0) * avg_check, 2)

            rows.append({
                "date": dt,
                "revenue": revenue,
                "users": users,
                "conversion": round(conv, 2),
                "channel": ch,
                "region": reg,
            })

    return pd.DataFrame(rows)


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        df = create_dataset()
        df.to_parquet(DATA_PATH, index=False)
        return df
    return pd.read_parquet(DATA_PATH)


if __name__ == "__main__":
    df = create_dataset()
    df.to_parquet(DATA_PATH, index=False)

    print(f"1.1 Датасет сохранён: {DATA_PATH}")
    print(f"Размер: {df.shape[0]} строк, {df.shape[1]} столбцов\n")
    print(df.head(8), "\n")
    print("Типы столбцов:")
    print(df.dtypes, "\n")
    print("Описательная статистика:")
    print(df[["revenue", "users", "conversion"]].describe().round(2))
