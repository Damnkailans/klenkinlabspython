# Задача 3. Чтение данных из внешних источников через Arrow
import io
from datetime import datetime

import pandas as pd
import pyarrow as pa
import pyarrow.ipc as ipc

if __name__ == "__main__":
    # 3.1 Создаём PyArrow Table с разными типами (int, string, timestamp, bool)
    table = pa.table({
        "id": pa.array([1, 2, 3, None, 5], type=pa.int64()),
        "name": pa.array(["Alice", "Bob", None, "Diana", "Eve"], type=pa.string()),
        "created_at": pa.array([
            datetime(2025, 1, 10, 9, 30),
            datetime(2025, 2, 14, 14, 0),
            datetime(2025, 3, 1, 18, 45),
            None,
            datetime(2025, 5, 20, 12, 15),
        ], type=pa.timestamp("us")),
        "is_active": pa.array([True, False, True, None, False], type=pa.bool_()),
    })
    print("3.1 Схема PyArrow Table:")
    print(table.schema, "\n")

    # 3.2 Конвертация в pandas с types_mapper=pd.ArrowDtype
    df_arrow = table.to_pandas(types_mapper=pd.ArrowDtype)

    # 3.3 Сравнение с обычной конвертацией to_pandas()
    df_default = table.to_pandas()

    comparison = pd.DataFrame({
        "to_pandas()": df_default.dtypes.astype(str),
        "to_pandas(types_mapper=pd.ArrowDtype)": df_arrow.dtypes.astype(str),
    })
    print("3.2-3.3 Сравнение типов после конвертации:")
    print(comparison, "\n")
    print(f"Память to_pandas():                       {df_default.memory_usage(deep=True).sum()} байт")
    print(f"Память to_pandas(types_mapper=ArrowDtype): {df_arrow.memory_usage(deep=True).sum()} байт\n")

    # 3.4 Имитация внешнего источника: поток Arrow IPC -> Arrow-backed DataFrame
    sink = io.BytesIO()
    with ipc.new_stream(sink, table.schema) as writer:
        writer.write_table(table)

    raw_bytes = sink.getvalue()
    with ipc.open_stream(io.BytesIO(raw_bytes)) as reader:
        received_table = reader.read_all()

    df_from_stream = received_table.to_pandas(types_mapper=pd.ArrowDtype)
    print(f"3.4 Получено из Arrow IPC-потока ({len(raw_bytes)} байт), строки={len(df_from_stream)}:")
    print(df_from_stream)
    print("\nТипы полученного DataFrame:")
    print(df_from_stream.dtypes)
