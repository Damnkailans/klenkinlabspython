# Задача 8. DuckDB: аналитика без загрузки в память
import duckdb
import pandas as pd
from sqlalchemy import create_engine

from common import OUT, sqlite_url, make_df, best_time, timed

# 8.1 Подключение к DuckDB в памяти
con = duckdb.connect()

# 8.2 Parquet-файл на 200 000 строк
df = make_df(200_000)
parquet_path = OUT / "events_200k.parquet"
df.to_parquet(parquet_path, index=False)

SQL = f"""
    SELECT category,
           COUNT(*)      AS n,
           SUM(amount)   AS total,
           AVG(amount)   AS avg_amount
    FROM read_parquet('{parquet_path.as_posix()}')
    GROUP BY category
    ORDER BY category
"""


def duck_on_parquet():
    return con.execute(SQL).df()


# 8.4 Сравнение с цепочкой pandas -> SQLite -> pandas
engine = create_engine(sqlite_url(OUT / "chain.db"))


def chain_pandas_sqlite():
    df.to_sql("t", engine, if_exists="replace", index=False, method="multi", chunksize=1000)
    return pd.read_sql_query("""
        SELECT category, COUNT(*) AS n, SUM(amount) AS total, AVG(amount) AS avg_amount
        FROM t GROUP BY category ORDER BY category""", engine)


def duck_on_dataframe():
    return con.execute("""
        SELECT category, COUNT(*) AS n, SUM(amount) AS total, AVG(amount) AS avg_amount
        FROM df GROUP BY category ORDER BY category""").df()


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(f"Parquet: {parquet_path.stat().st_size / 1024:.0f} КБ, {len(df):,} строк\n")

    res_duck = duck_on_parquet()
    print("8.2-8.3 DuckDB прямо по Parquet (результат - DataFrame):")
    print(res_duck.round(2), "\n")

    t_duck_parquet = best_time(duck_on_parquet)
    t_duck_df = best_time(duck_on_dataframe)
    res_chain, t_chain = timed(chain_pandas_sqlite)
    _, t_read_only = timed(lambda: pd.read_sql_query("SELECT category, COUNT(*) AS n FROM t GROUP BY category", engine))

    print("8.4 Сравнение:")
    print(f"  DuckDB по Parquet-файлу:            {t_duck_parquet:.4f} с")
    print(f"  DuckDB по DataFrame в памяти:       {t_duck_df:.4f} с")
    print(f"  pandas -> SQLite -> pandas (всё):   {t_chain:.2f} с  (запись {t_chain - t_read_only:.2f} с + запрос {t_read_only:.3f} с)")
    print(f"  DuckDB быстрее цепочки в ~{t_chain / t_duck_parquet:,.0f} раз(а)")

    same = (res_duck["n"].values == res_chain["n"].values).all() and \
           abs(res_duck["total"] - res_chain["total"]).max() < 1e-6
    print(f"\n  результаты DuckDB и SQLite совпадают: {same}")
    print("\nВывод: основное время цепочки уходит на переливку данных в SQLite. DuckDB читает Parquet на месте.")
