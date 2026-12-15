# Задача 1. Создать БД test.db, подключиться через sqlite3, выполнить SQL-команды
import sqlite3
from datetime import date, datetime

from common import BASE, OUT

db_path = OUT / "test.db"
db_path.unlink(missing_ok=True)

# 1.1 Создаём БД и таблицы из SQL.txt
con = sqlite3.connect(db_path)
con.executescript((BASE / "SQL.txt").read_text(encoding="utf-8"))

# 1.2 Версия БД
version = con.execute("SELECT sqlite_version()").fetchone()[0]

# 1.3 Опыт работы (полных лет с даты начала работы)
today = date.today()


def full_years(joined: str) -> int:
    d = datetime.strptime(joined, "%Y-%m-%d").date()
    return today.year - d.year - ((today.month, today.day) < (d.month, d.day))


rows = con.execute("SELECT Teacher_Id, Joining_Date FROM Teacher").fetchall()
con.executemany(
    "UPDATE Teacher SET Experience = ? WHERE Teacher_Id = ?",
    [(full_years(joined), tid) for tid, joined in rows],
)
con.commit()

if __name__ == "__main__":
    print(f"1.2 Версия SQLite (библиотека): {sqlite3.sqlite_version}")
    print(f"    Версия SQLite (SQL-запросом): {version}\n")

    # 1.4А Данные по школам и учителям
    print("1.4А Данные по школе")
    for school_id, name, places in con.execute("SELECT * FROM School ORDER BY School_Id"):
        print(f"  • ID школы: {school_id}")
        print(f"  • Название школы: {name}")
        print(f"  • Количество мест: {places}\n")

    print("Данные по учителю")
    for t in con.execute("SELECT * FROM Teacher ORDER BY Teacher_Id"):
        tid, name, school_id, joined, speciality, salary, exp = t
        print(f"  • ID Учителя: {tid}")
        print(f"  • Имя учителя: {name}")
        print(f"  • ID школы: {school_id}")
        print(f"  • Дата начала работы: {joined}")
        print(f"  • Специализация: {speciality}")
        print(f"  • Зарплата: {salary}")
        print(f"  • Опыт работы: {exp}\n")

    # 1.4Б Учителя с названием школы (JOIN)
    print("1.4Б Учителя с названием школы (JOIN)")
    query = """
        SELECT t.Teacher_Id, t.Teacher_Name, t.School_Id, s.School_Name,
               t.Joining_Date, t.Speciality, t.Salary, t.Experience
        FROM Teacher t
        JOIN School s ON s.School_Id = t.School_Id
        ORDER BY t.Teacher_Id
    """
    for tid, name, school_id, school_name, joined, speciality, salary, exp in con.execute(query):
        print(f"  • ID Учителя: {tid}")
        print(f"  • Имя учителя: {name}")
        print(f"  • ID школы: {school_id}")
        print(f"  • Название школы: {school_name}")
        print(f"  • Дата начала работы: {joined}")
        print(f"  • Специализация: {speciality}")
        print(f"  • Зарплата: {salary}")
        print(f"  • Опыт работы: {exp}\n")

con.close()
