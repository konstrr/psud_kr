import re
from pathlib import Path
import pandas as pd

XLSX_PATH = Path("data/Ind_god_2015-2025.xlsx")
OUT_CSV = Path("data/industry_index_rf.csv")

def main():
    # Читаем второй лист (название "1")
    df = pd.read_excel(XLSX_PATH, sheet_name="1", header=None)

    # Ищем строку с заголовками
    header_row = None
    for i, row in df.iterrows():
        if any("Наименование вида деятельности" in str(v) for v in row.values):
            header_row = i
            break
    if header_row is None:
        raise RuntimeError("Не найдена строка заголовков")

    # Берём первые 13 столбцов: название, код, 2015..2025
    headers = df.iloc[header_row].tolist()[:13]

    # Годы из заголовков
    years = []
    for h in headers[2:]:
        m = re.search(r"(\d{4})", str(h))
        years.append(m.group(1) if m else None)

    data = df.iloc[header_row + 1:, :13].copy()
    data.columns = ["activity_name", "activity_code"] + years

    # Убираем сноски и пустые строки
    data = data[data["activity_name"].notna()]
    data = data[~data["activity_name"].astype(str).str.match(r"^\d")]
    data = data[data["activity_name"].astype(str).str.strip() != ""]

    # Melt в long
    long_df = data.melt(
        id_vars=["activity_name", "activity_code"],
        var_name="year",
        value_name="index_value"
    )
    long_df["year"] = long_df["year"].astype(int)
    long_df["index_value"] = pd.to_numeric(long_df["index_value"], errors="coerce")
    long_df = long_df.dropna(subset=["index_value"])

    long_df = long_df[["activity_code", "activity_name", "year", "index_value"]]
    long_df = long_df.sort_values(["activity_code", "year"]).reset_index(drop=True)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    long_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print(f"Сохранено: {OUT_CSV}")
    print(f"Строк: {len(long_df)}")
    print(f"Видов деятельности: {long_df['activity_code'].nunique()}")
    print(f"Годы: {sorted(long_df['year'].unique())}")
    print("\nПервые 10 строк:")
    print(long_df.head(10))

if __name__ == "__main__":
    main()