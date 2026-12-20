import csv
from pathlib import Path
import psycopg2
from psycopg2 import Error

DB_CONFIG = {
    "host": "localhost",
    "port": 5434,
    "dbname": "ecology_db",
    "user": "ecology_user",
    "password": "ecology_pass",
}

DATA_DIR = Path("data")

REGION_ALIASES = {
    "Москва": "г. Москва",
    "Санкт-Петербург": "г. Санкт-Петербург",
    "Кемеровская область": "Кемеровская область - Кузбасс",
    "Республика Северная Осетия — Алания": "Республика Северная Осетия - Алания",
    "Ханты-Мансийский автономный округ — Югра": "Ханты-Мансийский автономный округ - Югра",
    "Чеченская республика": "Чеченская Республика",
    "Чувашская республика": "Чувашская Республика",
}

def load_population():
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG, client_encoding="UTF8")
        conn.autocommit = False
        cur = conn.cursor()

        print("Загрузка population.csv...")
        with open(DATA_DIR / "population.csv", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        inserted = 0
        skipped = 0

        for row in rows:
            region_name = row["region"].strip()
            region_name = REGION_ALIASES.get(region_name, region_name)
            year_val = int(row["year"])
            population = int(float(row["population"]))

            cur.execute("SELECT id FROM region WHERE name = %s", (region_name,))
            res = cur.fetchone()
            if not res:
                print(f"  ⚠️ Регион не найден: {region_name} — пропускаем")
                skipped += 1
                continue
            region_id = res[0]

            cur.execute("SELECT id FROM year WHERE year = %s", (year_val,))
            res = cur.fetchone()
            if not res:
                cur.execute("INSERT INTO year (year) VALUES (%s) RETURNING id", (year_val,))
                year_id = cur.fetchone()[0]
            else:
                year_id = res[0]

            cur.execute("""
                INSERT INTO population (region_id, year_id, population)
                VALUES (%s, %s, %s)
                ON CONFLICT (region_id, year_id) DO NOTHING
            """, (region_id, year_id, population))
            inserted += cur.rowcount

        conn.commit()
        print(f"\n✅ Загрузка завершена")
        print(f"Вставлено: {inserted}, пропущено: {skipped}, всего строк: {len(rows)}")

        cur.execute("SELECT COUNT(*) FROM population")
        print(f"Записей в population: {cur.fetchone()[0]}")

    except Error as e:
        if conn:
            conn.rollback()
        print(f"Ошибка: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    load_population()