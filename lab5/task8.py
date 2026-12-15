# Задача 8. Modin: ускорение pandas без изменения кода
import logging
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("MODIN_ENGINE", "dask")
os.environ.setdefault("MODIN_OUT_OF_CORE", "true")

try:
    import modin.pandas as mpd
except ModuleNotFoundError:
    venv_py = Path(__file__).resolve().parents[2] / ".venv" / "Scripts" / "python.exe"
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
        raise SystemExit(subprocess.run([str(venv_py), __file__]).returncode)
    raise

import numpy as np
import pandas as pd
from dask.distributed import Client

from common import OUT, timed

N = 2_000_000
CSV_OUT_OF_CORE = OUT / "modin_large.csv"


def make_dataset(n: int = N, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "id": np.arange(1, n + 1, dtype=np.int64),
        "category": rng.choice(["A", "B", "C", "D", "E"], size=n),
        "region": rng.choice(["North", "South", "West", "East"], size=n),
        "value": np.round(rng.normal(100.0, 25.0, size=n), 2),
        "qty": rng.integers(1, 20, size=n, dtype=np.int32),
    })


def pipeline(lib, df):
    # Одинаковый код для pandas и Modin (drop-in замена)
    filtered = df[df["value"] > 90]
    return filtered.groupby(["region", "category"])["value"].agg(["count", "mean", "sum"])


if __name__ == "__main__":
    logging.getLogger("distributed").setLevel(logging.ERROR)
    client = Client(n_workers=2, threads_per_worker=2, processes=False, silence_logs=logging.ERROR)
    try:
        df_base = make_dataset()
        if not CSV_OUT_OF_CORE.exists():
            df_base.to_csv(CSV_OUT_OF_CORE, index=False)

        # 8.1-8.2 Одинаковая операция в обычном pandas и в Modin
        mdf = mpd.DataFrame(df_base)

        res_pd, t_pd = timed(lambda: pipeline(pd, df_base))
        res_modin, t_modin = timed(lambda: repr(pipeline(mpd, mdf)))

        print(f"8.1-8.2 Сравнение на {N:,} строк (идентичный pandas API):")
        print(f"  pandas: {t_pd:.3f} с")
        print(f"  Modin:  {t_modin:.3f} с\n")

        # 8.3 Демонстрация out-of-core работы с большим файлом через Modin
        def modin_out_of_core():
            df_big = mpd.read_csv(CSV_OUT_OF_CORE)
            summary = df_big[df_big["qty"] >= 5].groupby("category")["value"].mean()
            return summary._to_pandas() if hasattr(summary, "_to_pandas") else summary

        res_ooc, t_ooc = timed(modin_out_of_core)
        print(f"8.3 Out-of-core чтение и агрегация CSV ({CSV_OUT_OF_CORE.stat().st_size / 1024**2:.1f} МБ) в Modin: {t_ooc:.3f} с")
        print(res_ooc.sort_index().round(2))
    finally:
        client.close()
