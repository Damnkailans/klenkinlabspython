# Задача 5. Chunking: таблицы, которые не помещаются в память
import sqlite3

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

from common import OUT, sqlite_url, timed, peak_memory_mb

db_path = OUT / "events.db"
engine = create_engine(sqlite_url(db_path))
N = 2_000_000
CHUNK = 100_000


# 5.1 Большая таблица events (2 000 000 строк)
def ensure_events():
    con = sqlite3.connect(db_path)
    try:
        have = con.execute("SELECT name FROM sqlite_master WHERE name = 'events'").fetchone()
        if have and con.execute("SELECT COUNT(*) FROM events").fetchone()[0] == N:
            return
        con.execute("DROP TABLE IF EXISTS events")
        con.execute("""CREATE TABLE events (
            event_id   INTEGER PRIMARY KEY,
            user_id    INTEGER NOT NULL,
            event_type TEXT    NOT NULL,
            amount     REAL    NOT NULL,
            created_at TEXT    NOT NULL)""")
        rng = np.random.default_rng(7)
        types = np.array(["view", "click", "cart", "purchase", "refund"])
        for start in range(0, N, 200_000):
            n = min(200_000, N - start)
            rows = zip(
                range(start + 1, start + n + 1),
                rng.integers(1, 100_001, n).tolist(),
                rng.choice(types, n).tolist(),
                rng.gamma(2.0, 50.0, n).round(2).tolist(),
                (np.datetime64("2024-01-01") + rng.integers(0, 365, n)).astype(str).tolist(),
            )
            con.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?)", rows)
        con.commit()
    finally:
        con.close()


ensure_events()

SQL_ALL = "SELECT event_id, user_id, event_type, amount FROM events"


# 5.2 Чтение целиком
def read_all():
    df = pd.read_sql_query(SQL_ALL, engine)
    return df.groupby("event_type")["amount"].agg(["count", "sum", "mean"])


# 5.3 Чтение по частям с агрегацией
def read_chunked():
    partials = []
    for chunk in pd.read_sql_query(SQL_ALL, engine, chunksize=CHUNK):
        partials.append(chunk.groupby("event_type")["amount"].agg(["count", "sum"]))
    total = pd.concat(partials).groupby(level=0).sum()
    total["mean"] = total["sum"] / total["count"]
    return total


# 5.4 Агрегация прямо в SQL
def sql_agg():
    return pd.read_sql_query("""
        SELECT event_type, COUNT(*) AS count, SUM(amount) AS sum, AVG(amount) AS mean
        FROM events GROUP BY event_type ORDER BY event_type
    """, engine, index_col="event_type")


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(f"5.1 events: {N:,} строк, файл {db_path.stat().st_size / 1024**2:.0f} МБ\n")

    res_all, t_all = timed(read_all)
    res_chunk, t_chunk = timed(read_chunked)
    res_sql, t_sql = timed(sql_agg)
    _, mem_all = peak_memory_mb(read_all)
    _, mem_chunk = peak_memory_mb(read_chunked)
    _, mem_sql = peak_memory_mb(sql_agg)

    print("5.2-5.4 Сравнение подходов:")
    print(f"  read_sql целиком:           {t_all:6.2f} с, пик памяти {mem_all:8.1f} МБ")
    print(f"  chunksize={CHUNK:,}:    {t_chunk:6.2f} с, пик памяти {mem_chunk:8.1f} МБ")
    print(f"  агрегация в SQL (GROUP BY): {t_sql:6.2f} с, пик памяти {mem_sql:8.1f} МБ")
    print(f"  chunking экономит память в {mem_all / mem_chunk:.0f} раз(а) по сравнению с чтением целиком\n")

    print("Результат агрегации по частям:")
    print(res_chunk.round(2), "\n")

    res_all, res_chunk, res_sql = [r.sort_index()[["count", "sum", "mean"]] for r in (res_all, res_chunk, res_sql)]
    print("5.4 Результаты совпадают:")
    print(f"  целиком == по частям: {np.allclose(res_all.values, res_chunk.values)}")
    print(f"  по частям == SQL:     {np.allclose(res_chunk.values, res_sql.values)}")
