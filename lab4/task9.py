# Задача 9. ETL-пайплайн: Extract -> Transform -> Load
import pandas as pd
from sqlalchemy import create_engine, text

from common import OUT, sqlite_url
import task3

engine = create_engine(sqlite_url(OUT / "lab.db"))


def extract() -> pd.DataFrame:
    query = text("""
        SELECT id, name, department, salary, hire_date
        FROM employees
        WHERE salary >= :min_salary
    """).bindparams(min_salary=50_000)
    return pd.read_sql_query(query, engine, parse_dates=["hire_date"])


def transform(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["salary_category"] = pd.cut(
        out["salary"],
        bins=[0, 70_000, 100_000, float("inf")],
        labels=["low", "medium", "high"],
        right=False,
    ).astype(str)
    out["tenure_years"] = ((pd.Timestamp.today().normalize() - out["hire_date"]).dt.days / 365.25).round(1)
    out["hire_date"] = out["hire_date"].dt.strftime("%Y-%m-%d")
    return out


def load(df: pd.DataFrame) -> None:
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS employees_enriched"))
        conn.execute(text("""
            CREATE TABLE employees_enriched (
                id              INTEGER PRIMARY KEY,
                name            TEXT    NOT NULL,
                department      TEXT    NOT NULL,
                salary          INTEGER NOT NULL,
                hire_date       TEXT    NOT NULL,
                salary_category TEXT    NOT NULL,
                tenure_years    REAL    NOT NULL
            )"""))
        df.to_sql("employees_enriched", conn, if_exists="append", index=False)


def report() -> pd.DataFrame:
    return pd.read_sql_query("""
        SELECT department,
               COUNT(*)                    AS employees,
               ROUND(AVG(salary))          AS avg_salary,
               MAX(salary)                 AS max_salary,
               ROUND(AVG(tenure_years), 1) AS avg_tenure_years
        FROM employees_enriched
        GROUP BY department
        ORDER BY avg_salary DESC
    """, engine)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", None)

    extracted = extract()
    print(f"9.1 Extract: прочитано {len(extracted)} из 12 сотрудников (salary >= 50000):")
    print(extracted, "\n")

    transformed = transform(extracted)
    print("9.2 Transform: добавлены salary_category и tenure_years:")
    print(transformed, "\n")

    load(transformed)
    print("9.3 Load: записано в таблицу employees_enriched. Итоговая агрегация по отделам (SQL):")
    print(report(), "\n")
    print("Распределение по категориям зарплаты:")
    print(pd.read_sql_query(
        "SELECT salary_category, COUNT(*) AS employees FROM employees_enriched GROUP BY salary_category ORDER BY MIN(salary)",
        engine,
    ))
