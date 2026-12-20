# Проектирование системы управления данными для оценки рисков здоровью населения

Учебный проект по дисциплине «Проектирование систем управления данными».  
Система собирает, хранит и анализирует открытые данные о выбросах, заболеваемости, населении и промышленном производстве по регионам РФ, рассчитывает интегральный индекс экологического риска и предоставляет ролевой доступ (аналитик, региональный инспектор, администратор).

## Стек

- **БД:** PostgreSQL 15 (Docker)
- **Серверная логика:** PL/pgSQL — функции, процедура, триггеры
- **Клиент:** Python 3.11 + Tkinter
- **Драйвер:** psycopg2
- **Анализ:** pandas, matplotlib, seaborn, scipy
- **Контейнеризация:** Docker Compose

## Структура проекта

```
psud_kr/
├── app/
│   ├── gui_app.py                # GUI (Tkinter)
│   ├── load_to_db.py             # загрузка выбросов, заболеваемости, пром-ти
│   ├── load_population.py        # загрузка населения
│   ├── parse_emissions.py        # парсер выбросов
│   ├── parse_statprivat.py       # парсер заболеваемости
│   ├── parse_population.py       # парсер населения
│   ├── parse_industry_rf.py      # парсер индексов промпроизводства
│   └── analyze.py                # корреляционный анализ, scatter-графики
├── data/                         # исходные CSV/HTML/XLSX
├── sql/
│   ├── 01_create_tables.sql      # таблицы, ограничения, индексы
│   ├── 02_insert_data.sql        # тестовые данные
│   ├── 03_queries.sql            # аналитические запросы
│   ├── 04_functions.sql          # calculate_risk_index, get_region_ranking
│   ├── 05_procedures.sql         # recalculate_risk_assessment
│   ├── 06_triggers.sql           # trg_check_emission_volume, trg_log_risk_change
│   └── 07_roles.sql              # роли и привилегии
├── docs/
│   └── figures/                  # графики (scatter и др.)
├── docker-compose.yml
├── .env.example
└── README.md
```

## Быстрый старт

### 1. Требования

- Docker Desktop (или Docker Engine + Compose)
- Python 3.11+
- Git

### 2. Клонирование

```bash
git clone <url-репозитория> psud_kr
cd psud_kr
```

### 3. Запуск БД

```bash
docker compose up -d
```

При первом запуске PostgreSQL автоматически выполнит все скрипты из `./sql` в алфавитном порядке: создаст таблицы, загрузит тестовые данные, создаст функции, процедуру, триггеры и роли.

Проверка:

```bash
docker ps
```

Контейнер `ecology_db` должен быть в статусе `Up (healthy)`.

### 4. Виртуальное окружение Python

```bash
python -m venv .venv
# Git Bash / Linux / macOS:
source .venv/Scripts/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
```

Установка зависимостей:

```bash
pip install -r requirements.txt
```

### 5. Загрузка реальных данных

```bash
python app/load_to_db.py
python app/load_population.py
```

### 6. Расчёт оценок риска

Войдите в GUI под ролью `regional_inspector` и нажмите «Пересчитать все риски»  
(или выполните в DBeaver):

```sql
DO $$
DECLARE r RECORD; y RECORD;
BEGIN
  FOR r IN SELECT id FROM region LOOP
    FOR y IN SELECT id FROM year WHERE year BETWEEN 2019 AND 2023 LOOP
      CALL recalculate_risk_assessment(r.id, y.id);
    END LOOP;
  END LOOP;
END $$;
```

### 7. Запуск GUI

```bash
python app/gui_app.py
```

Учётные записи (созданы в `07_roles.sql`):

| Роль | Логин | Пароль |
|---|---|---|
| Аналитик | `test_analyst` | `test_pass_analyst` |
| Региональный инспектор | `test_inspector` | `test_pass_inspector` |
| Администратор | `test_admin` | `test_pass_admin` |

### 8. Аналитика (графики)

```bash
python app/analyze.py
```

Графики сохраняются в `docs/figures/`.

## Параметры подключения

По умолчанию:

- host: `localhost`
- port: `5434`
- database: `ecology_db`
- user: `ecology_user`
- password: `ecology_pass`

Параметры заданы в `docker-compose.yml` и в `DB_CONFIG` внутри `app/gui_app.py`, `app/load_to_db.py`, `app/load_population.py`, `app/analyze.py`.

## Роли и доступ

- `analyst` — чтение всех таблиц, выполнение `calculate_risk_index` и `get_region_ranking`.
- `regional_inspector` — чтение + вызов `recalculate_risk_assessment`.
- `admin_app` — полный доступ + просмотр `audit_log`.

Подробнее — в `sql/07_roles.sql` и разделе 2.7 курсовой работы.

## Восстановление БД с нуля

```bash
docker compose down -v
docker compose up -d
python app/load_to_db.py
python app/load_population.py
```

Затем — пересчёт рисков через GUI (под инспектором) или SQL.

## Источники данных

- Выбросы: https://tochno.st/air_emissions
- Заболеваемость и население: https://statprivat.ru/zdo?r=5, https://statprivat.ru/demo2020?r=6
- Промышленность: https://roschart.ru/dataset/ind-sub-2018-indeks-promyshlennogo-proizvodstva1
- Справочные данные Росстата: https://rosstat.gov.ru