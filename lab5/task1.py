# Задача 1. Потребление памяти и скорость groupby: NumPy object vs Apache Arrow
import numpy as np
import pandas as pd
import pyarrow as pa

from common import best_time

N = 1_000_000


# 1.1 Создаём DataFrame из 1 000 000 строк и 3 строковых столбцов (NumPy object dtype)
def make_string_df(n: int = N, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cities = np.array(["Moscow", "Saint-Petersburg", "Novosibirsk", "Kazan", "Ekaterinburg", "Sochi"], dtype=object)
    segments = np.array(["B2C_Standard", "B2C_Premium", "B2B_Small", "B2B_Enterprise"], dtype=object)
    statuses = np.array(["active_paid_subscription", "trial_period_user", "churned_account", "pending_verification"], dtype=object)

    return pd.DataFrame({
        "city": pd.Series(rng.choice(cities, size=n), dtype="object"),
        "segment": pd.Series(rng.choice(segments, size=n), dtype="object"),
        "status": pd.Series(rng.choice(statuses, size=n), dtype="object"),
    })


if __name__ == "__main__":
    df_obj = make_string_df()

    # 1.2 Потребление памяти с NumPy object dtype
    mem_obj_mb = df_obj.memory_usage(deep=True).sum() / 1024 ** 2
    print("1.2 Типы NumPy object DataFrame:")
    print(df_obj.dtypes)
    print(f"Память (NumPy object): {mem_obj_mb:.2f} МБ\n")

    # 1.3 Преобразование в Arrow-типы и повторный замер памяти
    arrow_dtype = pd.ArrowDtype(pa.string())
    df_arrow = df_obj.astype({col: arrow_dtype for col in df_obj.columns})
    mem_arrow_mb = df_arrow.memory_usage(deep=True).sum() / 1024 ** 2
    saving_pct = (1 - mem_arrow_mb / mem_obj_mb) * 100

    print("1.3 Типы Arrow DataFrame:")
    print(df_arrow.dtypes)
    print(f"Память (Arrow):        {mem_arrow_mb:.2f} МБ")
    print(f"Экономия памяти:       {saving_pct:.1f}% (в {mem_obj_mb / mem_arrow_mb:.2f} раза меньше)\n")

    # 1.4 Сравнение скорости агрегации groupby
    def agg_obj():
        return df_obj.groupby(["city", "segment"], observed=True)["status"].count()

    def agg_arrow():
        return df_arrow.groupby(["city", "segment"], observed=True)["status"].count()

    t_obj = best_time(agg_obj)
    t_arrow = best_time(agg_arrow)

    print("1.4 Скорость groupby(['city', 'segment'])['status'].count():")
    print(f"  NumPy object: {t_obj:.4f} с")
    print(f"  ArrowDtype:   {t_arrow:.4f} с")
    print(f"  Ускорение:    в {t_obj / t_arrow:.2f} раза")
