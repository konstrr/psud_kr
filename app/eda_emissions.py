from pathlib import Path
import pandas as pd

CSV_PATH = Path("data/data_air_emissions_regions_147_v20250515.csv")

def main():
    print(f"Файл: {CSV_PATH}")
    print(f"Существует: {CSV_PATH.exists()}\n")

    # Пробуем прочитать с автоопределением разделителя
    df = pd.read_csv(CSV_PATH, sep=None, engine="python", encoding="utf-8")
    print(f"Размер: {df.shape[0]} строк, {df.shape[1]} столбцов\n")

    print("=== КОЛОНКИ ===")
    for c in df.columns:
        print(f"  {c}: {df[c].dtype}, примеры: {df[c].dropna().head(3).tolist()}")
    print()

    # Уникальные значения ключевых колонок
    def show_unique(col, limit=30):
        if col in df.columns:
            vals = df[col].dropna().unique()
            print(f"--- {col} (уникальных: {len(vals)}) ---")
            if len(vals) <= limit:
                print(sorted(vals, key=str))
            else:
                print(f"Первые {limit}:", sorted(vals, key=str)[:limit])
            print()

    show_unique("indicator_section")
    show_unique("indicator_name")
    show_unique("indicator_unit")
    show_unique("object_level")
    show_unique("year")

    # Для регионов и веществ — только количество и примеры
    for col in ["region_name", "pollutant_name", "object_name"]:
        if col in df.columns:
            print(f"--- {col}: уникальных {df[col].nunique()}, примеры: {df[col].dropna().unique()[:5].tolist()}")
    print()

    # Пропуски и специальные значения
    print("=== ПРОПУСКИ ===")
    print(df.isna().sum())
    print()

    for col in df.columns:
        if df[col].dtype == "object":
            n_nd = df[col].astype(str).str.upper().eq("ND").sum()
            n_cd = df[col].astype(str).str.upper().eq("CD").sum()
            if n_nd or n_cd:
                print(f"{col}: ND={n_nd}, CD={n_cd}")

    # Аномальные значения в indicator_value
    if "indicator_value" in df.columns:
        vals = pd.to_numeric(df["indicator_value"], errors="coerce")
        print("\n=== indicator_value ===")
        print(vals.describe())
        print(f"Значений >= 9999999999: {(vals >= 9999999999).sum()}")
        print(f"Отрицательных: {(vals < 0).sum()}")

    # Топ-10 регионов по сумме выбросов за последний год
    if {"region_name", "year", "indicator_value", "indicator_name"}.issubset(df.columns):
        d = df[df["indicator_name"].astype(str).str.strip() == "Всего выброшено в атмосферу"].copy()
        d["indicator_value"] = pd.to_numeric(d["indicator_value"], errors="coerce")
        d = d[(d["indicator_value"] >= 0) & (d["indicator_value"] < 9999999999)]

        if len(d) == 0:
            print("Нет данных для показателя 'Всего выброшено в атмосферу'")
        else:
            last_year = int(d["year"].max())
            print(f"\n=== ТОП-10 РЕГИОНОВ ПО ВЫБРОСАМ ({last_year}) ===")
            top = (d[d["year"] == last_year]
                    .groupby("region_name")["indicator_value"]
                    .sum()
                    .sort_values(ascending=False)
                    .head(10))
            print(top)

            print(f"\n=== ТОП-10 ВЕЩЕСТВ ПО ВЫБРОСАМ ({last_year}) ===")
            top_p = (d[d["year"] == last_year]
                    .groupby("pollutant_name")["indicator_value"]
                    .sum()
                    .sort_values(ascending=False)
                    .head(10))
            print(top_p)

if __name__ == "__main__":
    main()