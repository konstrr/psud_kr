from pathlib import Path
import pandas as pd
import re

RESPIRATORY_HTML = Path("data/morbidity_respiratory_per100k.html")
CIRCULATORY_HTML = Path("data/morbidity_circulatory_per100k.html")
OUT_CSV = Path("data/morbidity_per100k.csv")

DISEASE_CLASSES = {
    RESPIRATORY_HTML: "Болезни органов дыхания",
    CIRCULATORY_HTML: "Болезни системы кровообращения",
}

def clean_number(x):
    if pd.isna(x):
        return None
    s = str(x).replace("\xa0", "").replace(" ", "").strip()
    if s == "" or s.lower() in ("nan", "-"):
        return None
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None

def parse_one(html_path: Path, disease_class: str) -> pd.DataFrame:
    tables = pd.read_html(html_path, encoding="utf-8")
    target = None
    for t in tables:
        if t.shape[1] >= 3 and t.astype(str).apply(
            lambda col: col.str.contains("Алтайский край", na=False)
        ).any().any():
            target = t
            break
    if target is None:
        raise RuntimeError(f"Таблица не найдена в {html_path}")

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

    target = target[~target["region"].astype(str).str.contains("Россия", na=False)]

    long_df = target.melt(id_vars=["region"], var_name="year", value_name="value")
    long_df["year"] = long_df["year"].astype(int)
    long_df["value"] = long_df["value"].apply(clean_number)
    long_df = long_df.dropna(subset=["value"])
    long_df["disease_class"] = disease_class
    return long_df[["region", "year", "disease_class", "value"]]

def main():
    parts = []
    for html_path, disease_class in DISEASE_CLASSES.items():
        if not html_path.exists():
            print(f"⚠️ Файл не найден: {html_path} — пропускаем")
            continue
        print(f"Парсим: {html_path.name} → {disease_class}")
        df = parse_one(html_path, disease_class)
        print(f"  строк: {len(df)}, регионов: {df['region'].nunique()}")
        parts.append(df)

    if not parts:
        raise RuntimeError("Нет данных")

    combined = pd.concat(parts, ignore_index=True)
    combined = combined.sort_values(["disease_class", "region", "year"]).reset_index(drop=True)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nСохранено: {OUT_CSV}, строк: {len(combined)}")
    print(combined.head(10))

if __name__ == "__main__":
    main()