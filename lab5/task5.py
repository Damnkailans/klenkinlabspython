# Задача 5. Конвертация DataFrame в Arrow Table, фильтрация и агрегация
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc

from task4 import CSV_PATH, ensure_csv

if __name__ == "__main__":
    ensure_csv()
    df_arrow = pd.read_csv(CSV_PATH, dtype_backend="pyarrow")

    # 5.1 Конвертация DataFrame в Arrow Table
    table = pa.Table.from_pandas(df_arrow)

    # 5.2 Схема таблицы и количество строк
    print("5.1-5.2 Схема Arrow Table:")
    print(table.schema)
    print(f"Количество строк: {table.num_rows:,}\n")

    # 5.3 Фильтрация: value > 0 и category != "D"
    mask = pc.and_(
        pc.greater(table["value"], 0),
        pc.not_equal(table["category"], "D"),
    )
    filtered_table = table.filter(mask)
    print(f"5.3 После фильтрации (value > 0 и category != 'D'): {filtered_table.num_rows:,} строк\n")

    # 5.4 Среднее значение value по каждой категории через pyarrow.compute.group_by
    agg_table = filtered_table.group_by("category").aggregate([("value", "mean")])
    agg_df = agg_table.to_pandas(types_mapper=pd.ArrowDtype).sort_values("category").reset_index(drop=True)
    print("5.4 Среднее value по категориям (PyArrow group_by):")
    print(agg_df, "\n")

    # 5.5 Преобразование отфильтрованной таблицы обратно в pandas с ArrowDtype
    df_result = filtered_table.to_pandas(types_mapper=pd.ArrowDtype)
    print("5.5 Первые 5 строк результата в pandas:")
    print(df_result.head(), "\n")

    # 5.6 Проверка, что типы столбцов являются ArrowDtype
    print("5.6 Типы столбцов результата:")
    for col, dt in df_result.dtypes.items():
        print(f"  {col:<12} {str(dt):<24} ArrowDtype={isinstance(dt, pd.ArrowDtype)}")

    all_arrow = all(isinstance(dt, pd.ArrowDtype) for dt in df_result.dtypes)
    print(f"\nВсе столбцы используют ArrowDtype: {all_arrow}")
