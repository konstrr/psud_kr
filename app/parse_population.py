import re
from pathlib import Path
import pandas as pd

HTML_PATH = Path("data/Численность населения России по округам и регионам.html")
OUT_CSV = Path("data/population.csv")

def clean_number(x):
    if pd.isna(x):
        return None
    s = str(x).replace("\xa0", "").replace(" ", "").strip()
    if s == "" or s.lower() in ("nan", "-"):
        return None
    try:
        return int(float(s))
    except ValueError:
        return None

def main():
    tables = pd.read_html(HTML_PATH, encoding="utf-8")
    print(f"Найдено таблиц: {len(tables)}")

    target = None
    for i, t in enumerate(tables):
        if t.shape[1] >= 3 and t.astype(str).apply(
            lambda col: col.str.contains("Алтайский край", na=False)
        ).any().any():
            target = t
            print(f"Используем таблицу #{i}, shape={t.shape}")
            break

    if target is None:
        raise RuntimeError("Таблица с регионами не найдена")

    # Заголовок с годами может быть в первой строке данных
    first_row = target.iloc[0].astype(str).tolist()
    if any("2019" in str(v) for v in first_row):
        years = []
        for v in first_row[1:]:
            m = re.search(r"(\d{4})", str(v))
            years.append(m.group(1) if m else None)
        target = target.iloc[1:].reset_index(drop=True)
        target.columns = ["region"] + [y for y in years if y]
    else:
        cols = ["region"] + [
            re.search(r"(\d{4})", str(c)).group(1)
            if re.search(r"(\d{4})", str(c)) else str(c)
            for c in target.columns[1:]
        ]
        target.columns = cols

    # Убираем строку "Россия"
    target = target[~target["region"].astype(str).str.contains("Россия", na=False)]

    long_df = target.melt(id_vars=["region"], var_name="year", value_name="population")
    long_df["year"] = long_df["year"].astype(int)
    long_df["population"] = long_df["population"].apply(clean_number)
    long_df = long_df.dropna(subset=["population"])
    long_df = long_df.sort_values(["region", "year"]).reset_index(drop=True)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    long_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print(f"Сохранено: {OUT_CSV}, строк: {len(long_df)}")
    print("Регионов:", long_df["region"].nunique())
    print("Годы:", sorted(long_df["year"].unique()))
    print(long_df.head(10))

if __name__ == "__main__":
    main()