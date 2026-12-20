import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy.stats import pearsonr, spearmanr

# ============================================
# Конфигурация подключения
# ============================================
DB_CONFIG = {
    "host": "localhost",
    "port": 5434,
    "dbname": "ecology_db",
    "user": "ecology_user",
    "password": "ecology_pass",
}

OUT_DIR = Path("docs/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def analyze_class(conn, disease_class_name, filename_suffix):
    """Строит scatter в лог-шкале и считает корреляции для одного класса болезней."""
    query = """
        SELECT
            r.name AS region,
            y.year,
            SUM(e.volume_tons) / p.population AS emissions_per_capita,
            AVG(m.value) AS morbidity_per_100k
        FROM emission e
        JOIN region r ON e.region_id = r.id
        JOIN year y ON e.year_id = y.id
        JOIN population p ON p.region_id = e.region_id AND p.year_id = e.year_id
        JOIN morbidity m ON m.region_id = e.region_id AND m.year_id = e.year_id
        JOIN disease_class d ON m.disease_class_id = d.id
        WHERE y.year = 2023
          AND d.name = %s
        GROUP BY r.name, y.year, p.population
    """
    df = pd.read_sql(query, conn, params=(disease_class_name,)).dropna()
    print(f"\n=== {disease_class_name} (2023), строк: {len(df)} ===")

    # Фильтр выбросов
    df_filtered = df[
        (df["morbidity_per_100k"] < 500000) &
        (df["emissions_per_capita"] < 2.0)
    ].copy()
    print(f"После фильтра выбросов: {len(df_filtered)}")

    # Корреляции
    if len(df_filtered) > 2:
        r_p, p_p = pearsonr(df_filtered["emissions_per_capita"], df_filtered["morbidity_per_100k"])
        r_s, p_s = spearmanr(df_filtered["emissions_per_capita"], df_filtered["morbidity_per_100k"])
        print(f"Пирсон: r = {r_p:.4f}, p = {p_p:.4g}")
        print(f"Спирмен: rho = {r_s:.4f}, p = {p_s:.4g}")
    else:
        print("Недостаточно данных для корреляции")

    # Scatter в лог-шкале
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df_filtered,
        x="emissions_per_capita",
        y="morbidity_per_100k",
        alpha=0.7,
    )
    plt.xscale("log")
    plt.yscale("log")
    plt.title(f"Выбросы на душу vs {disease_class_name} (2023, лог-шкала, без выбросов)")
    plt.xlabel("Выбросы на душу населения, тонн/чел. (log)")
    plt.ylabel("Заболеваемость на 100 000 (log)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / f"scatter_log_{filename_suffix}.png", dpi=150)
    plt.close()
    print(f"Сохранено: scatter_log_{filename_suffix}.png")

    return df_filtered


def main():
    conn = psycopg2.connect(**DB_CONFIG, client_encoding="UTF8")

    # 1. Болезни органов дыхания
    analyze_class(conn, "Болезни органов дыхания", "respiratory")

    # 2. Болезни системы кровообращения
    analyze_class(conn, "Болезни системы кровообращения", "circulatory")

    conn.close()
    print("\n✅ Аналитика завершена. Графики в", OUT_DIR)


if __name__ == "__main__":
    main()