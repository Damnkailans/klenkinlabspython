# Задача 3. SQLAlchemy: lab.db, таблица employees, чтение двумя способами
import pandas as pd
from sqlalchemy import create_engine

from common import OUT, sqlite_url

# 3.1 SQLite-файл lab.db через SQLAlchemy
engine = create_engine(sqlite_url(OUT / "lab.db"))

# 3.2 DataFrame employees: id, name, department, salary, hire_date
employees = pd.DataFrame({
    "id": range(1, 13),
    "name": ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank",
             "Grace", "Henry", "Ivan", "Julia", "Kirill", "Lena"],
    "department": ["IT", "HR", "IT", "Finance", "HR", "IT",
                   "Finance", "Sales", "Sales", "IT", "HR", "Finance"],
    "salary": [120000, 45000, 98000, 76000, 52000, 134000,
               88000, 61000, 47000, 105000, 39000, 92000],
    "hire_date": pd.to_datetime(["2018-03-12", "2020-07-01", "2019-11-15", "2016-04-18",
                                 "2022-02-10", "2017-09-30", "2021-12-12", "2023-05-20",
                                 "2024-01-08", "2015-06-25", "2023-09-01", "2019-08-14"]),
})

# 3.3 Заполняем таблицу через to_sql
employees.to_sql("employees", engine, if_exists="replace", index=False)

if __name__ == "__main__":
    # 3.4 Чтение: read_sql_table и read_sql_query
    df_table = pd.read_sql_table("employees", engine, parse_dates=["hire_date"])
    df_query = pd.read_sql_query(
        "SELECT id, name, salary, hire_date FROM employees WHERE salary > 90000 ORDER BY salary DESC",
        engine,
        parse_dates=["hire_date"],
    )

    print("3.4 read_sql_table (вся таблица):")
    print(df_table, "\n")
    print(df_table.dtypes, "\n")
    print("3.4 read_sql_query (фильтрация и сортировка на стороне БД):")
    print(df_query)
