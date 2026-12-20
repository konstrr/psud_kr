from pathlib import Path
import pandas as pd

CSV_PATH = Path("data/data_air_emissions_regions_147_v20250515.csv")
OUT_CSV = Path("data/emissions.csv")

# Показатель, который берём как основной
TARGET_INDICATOR = "Всего выброшено в атмосферу"

# Вещества: берём "Всего" (суммарно по всем веществам).
# Если нужны отдельные вещества (диоксид серы, оксид азота и т.д.) — можно расширить.
TARGET_POLLUTANTS = ["Всего"]

def main():
    print(f"Читаем {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH, sep=None, engine="python", encoding="utf-8")
    print(f"Исходно строк: {len(df)}")

    # 1. Только регионы
    df = df[df["object_level"].astype(str).str.strip() == "Регион"].copy()
    print(f"После фильтра object_level == 'Регион': {len(df)}")

    # 2. Нужный показатель
    df = df[df["indicator_name"].astype(str).str.strip() == TARGET_INDICATOR].copy()
    print(f"После фильтра indicator_name == '{TARGET_INDICATOR}': {len(df)}")

    # 3. Нужные вещества
    df = df[df["pollutant_name"].astype(str).str.strip().isin(TARGET_POLLUTANTS)].copy()
    print(f"После фильтра pollutant_name in {TARGET_POLLUTANTS}: {len(df)}")

    # 4. Числовое значение, убираем аномалии
    df["indicator_value"] = pd.to_numeric(df["indicator_value"], errors="coerce")
    df = df[(df["indicator_value"] >= 0) & (df["indicator_value"] < 9999999999)].copy()
    print(f"После очистки значений: {len(df)}")

    # 5. Убираем CD в region_name (на всякий случай)
    df = df[df["region_name"].astype(str).str.strip() != "CD"].copy()

    # 6. Группировка по региону и году
    result = (
        df.groupby(["region_name", "year", "pollutant_name"], as_index=False)["indicator_value"]
          .sum()
          .rename(columns={
              "region_name": "region",
              "pollutant_name": "pollutant",
              "indicator_value": "volume_tons"
          })
    )

    result["volume_tons"] = result["volume_tons"].round(3)
    result = result.sort_values(["region", "year"]).reset_index(drop=True)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print(f"\nСохранено: {OUT_CSV}")
    print(f"Строк: {len(result)}")
    print(f"Регионов: {result['region'].nunique()}")
    print(f"Годы: {sorted(result['year'].unique())}")
    print(f"Веществ: {result['pollutant'].unique().tolist()}")
    print("\nПервые 10 строк:")
    print(result.head(10))

if __name__ == "__main__":
    main()