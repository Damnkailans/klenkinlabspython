# Задача 2. Явное управление Arrow-типами
import pandas as pd
import pyarrow as pa

from common import OUT

if __name__ == "__main__":
    # 2.1 Series с типом int64[pyarrow] и пропусками (pd.NA)
    s_int = pd.Series([10, None, 30, pd.NA, 50], dtype="int64[pyarrow]")
    print("2.1 Series int64[pyarrow] с пропусками:")
    print(s_int)
    print(f"dtype: {s_int.dtype!r}, класс: {type(s_int.dtype)}, пропусков: {s_int.isna().sum()}\n")

    # 2.2 Сравнение pd.ArrowDtype(pa.string()) и "string[pyarrow]"
    s_arrow_dtype = pd.Series(["alpha", "beta", None], dtype=pd.ArrowDtype(pa.string()))
    s_str_pyarrow = pd.Series(["alpha", "beta", None], dtype="string[pyarrow]")

    print("2.2 Сравнение pd.ArrowDtype(pa.string()) и 'string[pyarrow]':")
    print(f"  ArrowDtype(pa.string()): dtype={s_arrow_dtype.dtype!r}, тип={type(s_arrow_dtype.dtype)}, isinstance ArrowDtype={isinstance(s_arrow_dtype.dtype, pd.ArrowDtype)}")
    print(f"  'string[pyarrow]':       dtype={s_str_pyarrow.dtype!r}, тип={type(s_str_pyarrow.dtype)}, isinstance ArrowDtype={isinstance(s_str_pyarrow.dtype, pd.ArrowDtype)}\n")

    # 2.3 Чтение Parquet-файла с dtype_backend="pyarrow"
    sample_path = OUT / "task2_sample.parquet"
    df_src = pd.DataFrame({
        "id": pd.Series([1, 2, 3, 4], dtype=pd.ArrowDtype(pa.int64())),
        "score": pd.Series([95.5, None, 88.0, 72.5], dtype=pd.ArrowDtype(pa.float64())),
        "name_arrow": pd.Series(["Анна", "Борис", None, "Дарья"], dtype=pd.ArrowDtype(pa.string())),
        "name_str_pa": pd.Series(["Анна", "Борис", None, "Дарья"], dtype="string[pyarrow]"),
        "active": pd.Series([True, False, None, True], dtype=pd.ArrowDtype(pa.bool_())),
    })
    df_src.to_parquet(sample_path, index=False)

    df_read_pa = pd.read_parquet(sample_path, dtype_backend="pyarrow")
    print("2.3 Типы после pd.read_parquet(..., dtype_backend='pyarrow'):")
    print(df_read_pa.dtypes, "\n")

    # 2.4 Round-trip: DataFrame -> Parquet -> pandas с сохранением Arrow-типов
    roundtrip_path = OUT / "task2_roundtrip.parquet"
    df_arrow = pd.DataFrame({
        "id": pd.Series([101, 102, None, 104], dtype=pd.ArrowDtype(pa.int64())),
        "city": pd.Series(["Moscow", "Kazan", "Sochi", None], dtype=pd.ArrowDtype(pa.string())),
        "amount": pd.Series([1200.5, 450.0, None, 980.25], dtype=pd.ArrowDtype(pa.float64())),
        "is_vip": pd.Series([True, False, False, None], dtype=pd.ArrowDtype(pa.bool_())),
    })
    df_arrow.to_parquet(roundtrip_path, index=False)

    df_back_default = pd.read_parquet(roundtrip_path)
    df_back_arrow = pd.read_parquet(roundtrip_path, dtype_backend="pyarrow")

    print("2.4 Round-trip исходные типы:")
    print(df_arrow.dtypes, "\n")
    print("Round-trip после read_parquet() без dtype_backend:")
    print(df_back_default.dtypes, "\n")
    print("Round-trip после read_parquet(dtype_backend='pyarrow'):")
    print(df_back_arrow.dtypes)
    all_arrow = all(isinstance(dt, pd.ArrowDtype) for dt in df_back_arrow.dtypes)
    print(f"Все столбцы остались ArrowDtype: {all_arrow}")
    print(f"Значения и пропуски совпадают: {df_arrow.equals(df_back_arrow)}")
