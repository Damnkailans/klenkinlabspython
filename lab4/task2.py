# Задача 2. Students.db: sqlite3 + pandas
import shutil
import sqlite3

import pandas as pd

from common import BASE, OUT

# 2.1-2.2 Подключение к рабочей копии Students.db
db_path = OUT / "Students_work.db"
shutil.copyfile(BASE / "Students.db", db_path)
con = sqlite3.connect(db_path)

# 2.3 Выгружаем таблицу Students в DataFrame
students = pd.read_sql_query("SELECT * FROM Students", con)

# 2.4 Добавляем 3 новых студентов
new_students = pd.DataFrame({
    "Student_id": [205, 206, 207],
    "Student_name": ["Мария", "Дмитрий", "Ольга"],
    "School_id": [1, 2, 3],
})
new_students.to_sql("Students", con, if_exists="append", index=False)

# 2.5 Создаём таблицу Cars (Car, Student_Id) и добавляем машины
con.execute("DROP TABLE IF EXISTS Cars")
con.execute("""
    CREATE TABLE Cars (
        Car        TEXT    NOT NULL,
        Student_Id INTEGER NOT NULL REFERENCES Students(Student_id)
    )
""")
cars = pd.DataFrame({
    "Car": ["Toyota Camry", "Lada Vesta", "Kia Rio"],
    "Student_Id": [205, 206, 207],
})
cars.to_sql("Cars", con, if_exists="append", index=False)
con.commit()

# 2.6 DataFrame Student_Name + Car, вывод и запись в task2.xlsx
result = pd.read_sql_query("""
    SELECT s.Student_name AS Student_Name, c.Car
    FROM Cars c
    JOIN Students s ON s.Student_id = c.Student_Id
    ORDER BY s.Student_id
""", con)

xlsx_path = BASE / "task2.xlsx"
result.to_excel(xlsx_path, index=False)

if __name__ == "__main__":
    print("2.3 Таблица Students до добавления:")
    print(students, "\n")
    print("2.4 Students после добавления трёх студентов:")
    print(pd.read_sql_query("SELECT * FROM Students", con), "\n")
    print("2.5 Таблица Cars:")
    print(pd.read_sql_query("SELECT * FROM Cars", con), "\n")
    print("2.6 Student_Name + Car (записано в task2.xlsx):")
    print(result)
    print("\nФайл:", xlsx_path)

con.close()
