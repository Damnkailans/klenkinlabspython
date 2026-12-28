"""Общие утилиты для лабораторной работы 8: папка вывода, шрифты и датасет."""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)


def setup_cyrillic_font() -> None:
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False


def load_marketing_dataset() -> pd.DataFrame:
    lab6_data = BASE.parent / "lab6" / "output" / "marketing_data.parquet"
    if lab6_data.exists():
        return pd.read_parquet(lab6_data)

    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-01-01", periods=182, freq="D")
    channels = ["organic", "ads", "email", "social"]
    regions = ["North", "South", "East", "West"]
    ch_users = {"organic": 1200, "ads": 1600, "email": 700, "social": 950}
    ch_conv = {"organic": 4.2, "ads": 2.8, "email": 5.1, "social": 2.2}
    reg_mult = {"North": 1.15, "South": 0.95, "East": 1.05, "West": 1.25}

    rows = []
    for i, dt in enumerate(dates):
        trend = 1.0 + 0.0015 * i
        season = 1.0 + 0.12 * np.sin(2 * np.pi * i / 7)
        for ch in channels:
            reg = regions[(i + channels.index(ch)) % len(regions)]
            users = max(int(rng.normal(ch_users[ch] * trend * season, 140)), 150)
            conv = float(np.clip(rng.normal(ch_conv[ch], 0.65), 0.5, 9.5))
            avg_check = rng.normal(24.0, 2.5) * reg_mult[reg]
            rows.append({
                "date": dt,
                "revenue": round(users * (conv / 100.0) * avg_check, 2),
                "users": users,
                "conversion": round(conv, 2),
                "channel": ch,
                "region": reg,
            })
    return pd.DataFrame(rows)
