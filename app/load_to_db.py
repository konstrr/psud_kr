import csv
from pathlib import Path
import psycopg2
from psycopg2 import Error

# Параметры подключения (суперпользователь, созданный в docker-compose.yml)
DB_CONFIG = {
    "host": "localhost",
    "port": 5434,
    "dbname": "ecology_db",
    "user": "ecology_user",
    "password": "ecology_pass",
}
REGION_ALIASES = {
    "Москва": "г. Москва",
    "Санкт-Петербург": "г. Санкт-Петербург",
    "Кемеровская область": "Кемеровская область - Кузбасс",
    "Республика Северная Осетия — Алания": "Республика Северная Осетия - Алания",
    "Ханты-Мансийский автономный округ — Югра": "Ханты-Мансийский автономный округ - Югра",
    "Чеченская республика": "Чеченская Республика",
    "Чувашская республика": "Чувашская Республика",
}

DATA_DIR = Path("data")

def load_csv_to_db():
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG, client_encoding='UTF8')
        conn.autocommit = False
        cur = conn.cursor()

        # ============================================
        # 1. Загрузка выбросов (emissions.csv)
        # ============================================
        print("Загрузка emissions.csv...")
        with open(DATA_DIR / "emissions.csv", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        inserted = 0
        for row in rows:
            region_name = REGION_ALIASES.get(row["region"].strip(), row["region"].strip())
            year_val = int(row["year"])
            pollutant_name = row["pollutant"].strip()
            volume = float(row["volume_tons"])

            # Получаем id из справочников (создаём, если нет)
            cur.execute("SELECT id FROM region WHERE name = %s", (region_name,))
            res = cur.fetchone()
            if res:
                region_id = res[0]
            else:
                cur.execute("INSERT INTO region (name) VALUES (%s) RETURNING id", (region_name,))
                region_id = cur.fetchone()[0]

            cur.execute("SELECT id FROM year WHERE year = %s", (year_val,))
            res = cur.fetchone()
            if res:
                year_id = res[0]
            else:
                cur.execute("INSERT INTO year (year) VALUES (%s) RETURNING id", (year_val,))
                year_id = cur.fetchone()[0]

            cur.execute("SELECT id FROM pollutant WHERE name = %s", (pollutant_name,))
            res = cur.fetchone()
            if res:
                pollutant_id = res[0]
            else:
                cur.execute("INSERT INTO pollutant (name) VALUES (%s) RETURNING id", (pollutant_name,))
                pollutant_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO emission (region_id, year_id, pollutant_id, volume_tons)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (region_id, year_id, pollutant_id) DO NOTHING
            """, (region_id, year_id, pollutant_id, volume))
            inserted += cur.rowcount

        print(f"  Вставлено/пропущено: {inserted} (всего строк: {len(rows)})")

        # ============================================
        # 2. Загрузка заболеваемости (morbidity_per100k.csv — на 100 000 населения)
        # ============================================
        print("Загрузка morbidity_per100k.csv...")
        with open(DATA_DIR / "morbidity_per100k.csv", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        inserted = 0
        for row in rows:
            region_name = REGION_ALIASES.get(row["region"].strip(), row["region"].strip())
            year_val = int(row["year"])
            disease_name = row["disease_class"].strip()
            value = float(row["value"])

            cur.execute("SELECT id FROM region WHERE name = %s", (region_name,))
            res = cur.fetchone()
            if res:
                region_id = res[0]
            else:
                cur.execute("INSERT INTO region (name) VALUES (%s) RETURNING id", (region_name,))
                region_id = cur.fetchone()[0]

            cur.execute("SELECT id FROM year WHERE year = %s", (year_val,))
            res = cur.fetchone()
            if res:
                year_id = res[0]
            else:
                cur.execute("INSERT INTO year (year) VALUES (%s) RETURNING id", (year_val,))
                year_id = cur.fetchone()[0]

            cur.execute("SELECT id FROM disease_class WHERE name = %s", (disease_name,))
            res = cur.fetchone()
            if res:
                disease_id = res[0]
            else:
                cur.execute("INSERT INTO disease_class (name) VALUES (%s) RETURNING id", (disease_name,))
                disease_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO morbidity (region_id, year_id, disease_class_id, value)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (region_id, year_id, disease_class_id) DO NOTHING
            """, (region_id, year_id, disease_id, value))
            inserted += cur.rowcount

        print(f"  Вставлено/пропущено: {inserted} (всего строк: {len(rows)})")

        # ============================================
        # 3. Загрузка индекса промпроизводства (industry_index_rf.csv)
        # ============================================
        print("Загрузка industry_index_rf.csv...")
        with open(DATA_DIR / "industry_index_rf.csv", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        inserted = 0
        for row in rows:
            activity_code = row["activity_code"].strip()
            activity_name = row["activity_name"].strip()
            year_val = int(row["year"])
            index_value = float(row["index_value"])

            cur.execute("SELECT id FROM year WHERE year = %s", (year_val,))
            res = cur.fetchone()
            if res:
                year_id = res[0]
            else:
                cur.execute("INSERT INTO year (year) VALUES (%s) RETURNING id", (year_val,))
                year_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO industry_index_rf (activity_code, activity_name, year_id, index_value)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (activity_code, year_id) DO NOTHING
            """, (activity_code, activity_name, year_id, index_value))
            inserted += cur.rowcount

        print(f"  Вставлено/пропущено: {inserted} (всего строк: {len(rows)})")

        conn.commit()
        print("\n✅ Загрузка завершена")

        # Статистика
        cur.execute("SELECT COUNT(*) FROM region")
        print(f"Регионов: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM year")
        print(f"Лет: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM pollutant")
        print(f"Веществ: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM disease_class")
        print(f"Классов болезней: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM emission")
        print(f"Выбросов: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM morbidity")
        print(f"Заболеваемость: {cur.fetchone()[0]}")
        cur.execute("SELECT COUNT(*) FROM industry_index_rf")
        print(f"Промпроизводство РФ: {cur.fetchone()[0]}")

    except Error as e:
        if conn:
            conn.rollback()
        print(f"Ошибка: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    load_csv_to_db()