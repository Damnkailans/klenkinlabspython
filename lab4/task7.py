# Задача 7. Схема, индексы и типы данных
import sqlite3

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

from common import OUT, sqlite_url, timed

db_path = OUT / "schema_test.db"
db_path.unlink(missing_ok=True)
con = sqlite3.connect(db_path)

# 7.1 Таблица с явной схемой
con.execute("""
    CREATE TABLE orders (
        order_id    INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        status      TEXT    NOT NULL,
        amount      REAL    NOT NULL CHECK (amount >= 0),
        created_at  TEXT    NOT NULL
    )
""")

N = 500_000
rng = np.random.default_rng(3)
rows = zip(
    range(1, N + 1),
    rng.integers(1, 50_001, N).tolist(),
    rng.choice(["new", "paid", "shipped"], N).tolist(),
    rng.gamma(2.0, 50.0, N).round(2).tolist(),
    (np.datetime64("2024-01-01") + rng.integers(0, 365, N)).astype(str).tolist(),
)
con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", rows)
con.commit()

QUERY = "SELECT COUNT(*), SUM(amount) FROM orders WHERE customer_id = ?"
TEST_IDS = rng.integers(1, 50_001, 100).tolist()


def run_queries():
    for cid in TEST_IDS:
        con.execute(QUERY, (cid,)).fetchone()


def plan():
    return con.execute("EXPLAIN QUERY PLAN " + QUERY, (TEST_IDS[0],)).fetchone()[-1]


# 7.2-7.3 Индекс и замер SELECT с индексом и без
plan_before = plan()
_, t_without = timed(run_queries)

_, t_create = timed(lambda: con.execute("CREATE INDEX idx_orders_customer ON orders(customer_id)"))

plan_after = plan()
_, t_with = timed(run_queries)

if __name__ == "__main__":
    print(f"7.1 Таблица orders: {N:,} строк\n")
    print(f"7.3 План БЕЗ индекса: {plan_before}")
    print(f"    100 запросов:    {t_without:.3f} с  ({t_without / 100 * 1000:.2f} мс на запрос)\n")
    print(f"7.2 Индекс создан за {t_create:.2f} с")
    print(f"7.3 План С индексом: {plan_after}")
    print(f"    100 запросов:    {t_with:.4f} с  ({t_with / 100 * 1000:.3f} мс на запрос)")
    print(f"    ускорение: в {t_without / t_with:,.0f} раз(а)\n")
    print("Цена индекса: время на создание, место на диске и замедление INSERT/UPDATE.\n")

    # 7.4 Соответствие типов pandas -> SQLite
    engine = create_engine(sqlite_url(OUT / "types_test.db"))
    types_df = pd.DataFrame({
        "c_int64": pd.Series([1, 2, 3], dtype="int64"),
        "c_Int64_nullable": pd.Series([1, None, 3], dtype="Int64"),
        "c_float64": pd.Series([1.5, 2.5, 3.5], dtype="float64"),
        "c_bool": pd.Series([True, False, True], dtype="bool"),
        "c_object_str": pd.Series(["a", "b", "c"], dtype="object"),
        "c_datetime": pd.to_datetime(["2024-01-01", "2024-06-15", "2024-12-31"]),
        "c_category": pd.Series(["x", "y", "x"], dtype="category"),
    })
    try:
        types_df["c_string_pyarrow"] = pd.Series(["p", "q", "r"], dtype="string[pyarrow]")
    except Exception:
        pass

    types_df.to_sql("types_demo", engine, if_exists="replace", index=False)
    back = pd.read_sql_query("SELECT * FROM types_demo", engine)
    with engine.connect() as conn:
        sql_types = {r[1]: r[2] for r in conn.execute(text("PRAGMA table_info(types_demo)"))}

    report = pd.DataFrame({
        "dtype в pandas": types_df.dtypes.astype(str),
        "тип в SQLite": pd.Series(sql_types),
        "dtype после чтения": back.dtypes.astype(str),
    })
    pd.set_option("display.width", 200)
    print("7.4 Соответствие типов (записано через to_sql и прочитано обратно):")
    print(report, "\n")
    print("Что важно знать:")
    print(" - bool в SQLite - это 0/1: после чтения без явного приведения вернётся int, а не bool;")
    print(" - datetime хранится как текст ISO; чтобы получить datetime обратно, нужен parse_dates=[...];")
    print(" - category хранится как обычный текст: категориальность теряется;")
    print(" - nullable Int64 с пропуском (NULL) после чтения превращается в float64 (NULL -> NaN);")
    print(" - to_sql угадывает типы сам - для точной схемы создавайте таблицу через CREATE TABLE.")

con.close()
