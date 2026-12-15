# Задача 4. Параметризованные запросы и фильтрация в SQL
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

from common import OUT, sqlite_url, best_time, peak_memory_mb

engine = create_engine(sqlite_url(OUT / "lab.db"))
N = 500_000
TABLE = "employees_big"


def ensure_big_table():
    with engine.connect() as conn:
        exists = conn.execute(text("SELECT name FROM sqlite_master WHERE name = :t"), {"t": TABLE}).fetchone()
        if exists and conn.execute(text(f"SELECT COUNT(*) FROM {TABLE}")).scalar() == N:
            return
    rng = np.random.default_rng(1)
    big = pd.DataFrame({
        "id": np.arange(1, N + 1),
        "name": [f"Employee_{i}" for i in range(1, N + 1)],
        "department": rng.choice(["IT", "HR", "Finance", "Sales", "Legal"], N),
        "salary": rng.integers(30_000, 200_000, N),
        "hire_date": pd.Timestamp("2010-01-01") + pd.to_timedelta(rng.integers(0, 5000, N), unit="D"),
    })
    big.to_sql(TABLE, engine, if_exists="replace", index=False, chunksize=50_000)


ensure_big_table()

# 4.1 Параметризованный запрос
query = text(f"""
    SELECT id, name, department, salary, hire_date
    FROM {TABLE}
    WHERE department = :dept AND salary > :min_salary
""").bindparams(dept="IT", min_salary=150_000)


def filter_in_sql():
    return pd.read_sql_query(query, engine, parse_dates=["hire_date"])


def filter_in_pandas():
    df = pd.read_sql_query(f"SELECT * FROM {TABLE}", engine, parse_dates=["hire_date"])
    return df[(df["department"] == "IT") & (df["salary"] > 150_000)]


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(f"Таблица {TABLE}: {N:,} строк\n")

    sql_df = filter_in_sql()
    print("4.1 Результат запроса с параметрами (dept='IT', min_salary=150000):")
    print(sql_df.head(), f"\n... всего строк: {len(sql_df):,}\n")

    # 4.2-4.3 Сравнение: фильтр в pandas vs фильтр в SQL
    t_sql = best_time(filter_in_sql)
    t_pd = best_time(filter_in_pandas)
    _, mem_sql = peak_memory_mb(filter_in_sql)
    _, mem_pd = peak_memory_mb(filter_in_pandas)

    same = filter_in_pandas().reset_index(drop=True).equals(sql_df.reset_index(drop=True))
    print("4.2-4.3 Сравнение подходов:")
    print(f"  фильтр в SQL:    {t_sql:.3f} с, пик памяти {mem_sql:7.1f} МБ")
    print(f"  фильтр в pandas: {t_pd:.3f} с, пик памяти {mem_pd:7.1f} МБ")
    print(f"  выигрыш SQL: время в {t_pd / t_sql:.1f} раза, память в {mem_pd / mem_sql:.1f} раза")
    print(f"  результаты одинаковые: {same}")
    print("\nВывод: pandas-вариант сначала загружает все 500 000 строк, а потом выбрасывает почти все;")
    print("SQL-вариант отдаёт только нужные. Чем больше таблица, тем больше разница.")
