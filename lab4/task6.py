# Задача 6. Быстрая запись в БД
import sqlite3

import pandas as pd
from sqlalchemy import create_engine, text

from common import OUT, sqlite_url, make_df, timed

df = make_df(200_000)
db_path = OUT / "write_test.db"
db_path.unlink(missing_ok=True)
engine = create_engine(sqlite_url(db_path))


def reset(table: str):
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {table}"))


# 6.1 Три способа записи
def write_default():
    df.to_sql("t_default", engine, if_exists="replace", index=False)


def write_multi():
    df.to_sql("t_multi", engine, if_exists="replace", index=False, method="multi", chunksize=1000)


def write_native():
    con = sqlite3.connect(db_path)
    try:
        con.execute("DROP TABLE IF EXISTS t_native")
        con.execute("""CREATE TABLE t_native (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, category TEXT NOT NULL,
            amount REAL NOT NULL, created_at TEXT NOT NULL)""")
        rows = df.assign(created_at=df["created_at"].dt.strftime("%Y-%m-%d %H:%M:%S")).itertuples(index=False, name=None)
        con.executemany("INSERT INTO t_native VALUES (?, ?, ?, ?, ?)", rows)
        con.commit()
    finally:
        con.close()


# 6.3 if_exists: append и replace
def write_replace():
    df.to_sql("t_mode", engine, if_exists="replace", index=False, method="multi", chunksize=1000)


def write_append():
    df.to_sql("t_mode", engine, if_exists="append", index=False, method="multi", chunksize=1000)


if __name__ == "__main__":
    print(f"Строк для записи: {len(df):,}\n")

    results = {}
    for name, func in [("по умолчанию", write_default),
                       ("method='multi', chunksize=1000", write_multi),
                       ("sqlite3.executemany (native)", write_native)]:
        _, results[name] = timed(func)

    print("6.1-6.2 Время записи 200 000 строк:")
    base = results["по умолчанию"]
    for name, t in results.items():
        print(f"  {name:<34} {t:6.2f} с   (время = {t / base:.1f} от варианта по умолчанию)")

    with engine.connect() as conn:
        counts = {t: conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
                  for t in ("t_default", "t_multi", "t_native")}
    print(f"  строк в таблицах: {counts}\n")

    reset("t_mode")
    _, t_replace_1 = timed(write_replace)
    _, t_append = timed(write_append)
    _, t_replace_2 = timed(write_replace)
    with engine.connect() as conn:
        n_rows = conn.execute(text("SELECT COUNT(*) FROM t_mode")).scalar()
    print("6.3 if_exists (одинаковый способ записи method='multi'):")
    print(f"  replace (таблицы ещё нет):   {t_replace_1:.2f} с")
    print(f"  append  (+200 000 строк):    {t_append:.2f} с")
    print(f"  replace (таблица уже есть):  {t_replace_2:.2f} с   (старое удалено, снова {n_rows:,} строк)")
    print("\nВыводы:")
    print(" - 6.2: на SQLite method='multi' может оказаться медленнее умолчания, т.к. БД локальная без сети,")
    print("   а pandas и так вставляет через executemany в одной транзакции (без сборки огромного SQL-текста).")
    print(" - нативный executemany самый быстрый, потому что между кодом и движком БД нет лишних обёрток.")
    print(" - 6.3: replace удаляет старую таблицу и создаёт заново, а append дописывает строки к существующей.")
