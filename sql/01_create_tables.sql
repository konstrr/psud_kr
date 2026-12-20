-- ============================================
-- 01_create_tables.sql
-- Создание структуры БД: справочники, факты, служебные таблицы
-- ============================================

-- Удаляем всё в обратном порядке зависимостей (для пересоздания)
DROP TABLE IF EXISTS audit_log CASCADE;
DROP TABLE IF EXISTS risk_assessment CASCADE;
DROP TABLE IF EXISTS industry_index CASCADE;
DROP TABLE IF EXISTS morbidity CASCADE;
DROP TABLE IF EXISTS air_quality CASCADE;
DROP TABLE IF EXISTS emission CASCADE;
DROP TABLE IF EXISTS disease_class CASCADE;
DROP TABLE IF EXISTS pollutant CASCADE;
DROP TABLE IF EXISTS year CASCADE;
DROP TABLE IF EXISTS region CASCADE;
DROP TABLE IF EXISTS industry_index_rf CASCADE;
DROP TABLE IF EXISTS population CASCADE;
-- ============================================
-- Справочники
-- ============================================

CREATE TABLE region (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    federal_district VARCHAR(100)
);

CREATE TABLE year (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL UNIQUE CHECK (year BETWEEN 2000 AND 2100)
);

CREATE TABLE pollutant (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50),
    name VARCHAR(200) NOT NULL UNIQUE
);

CREATE TABLE disease_class (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL UNIQUE
);

-- ============================================
-- Фактовые таблицы
-- ============================================

CREATE TABLE emission (
    id SERIAL PRIMARY KEY,
    region_id INTEGER NOT NULL REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    pollutant_id INTEGER NOT NULL REFERENCES pollutant(id) ON DELETE RESTRICT,
    volume_tons NUMERIC(14,3) NOT NULL CHECK (volume_tons >= 0),
    UNIQUE (region_id, year_id, pollutant_id)
);

CREATE TABLE air_quality (
    id SERIAL PRIMARY KEY,
    region_id INTEGER NOT NULL REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    pollutant_id INTEGER NOT NULL REFERENCES pollutant(id) ON DELETE RESTRICT,
    avg_conc NUMERIC(10,4) CHECK (avg_conc >= 0),
    max_conc NUMERIC(10,4) CHECK (max_conc >= 0),
    UNIQUE (region_id, year_id, pollutant_id)
);

CREATE TABLE morbidity (
    id SERIAL PRIMARY KEY,
    region_id INTEGER NOT NULL REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    disease_class_id INTEGER NOT NULL REFERENCES disease_class(id) ON DELETE RESTRICT,
    value NUMERIC(12,2) NOT NULL CHECK (value >= 0),
    UNIQUE (region_id, year_id, disease_class_id)
);

CREATE TABLE industry_index (
    id SERIAL PRIMARY KEY,
    region_id INTEGER REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    activity_code VARCHAR(50),
    activity_name VARCHAR(300),
    index_value NUMERIC(10,2) NOT NULL,
    UNIQUE (year_id, activity_code)
);

-- ============================================
-- Расчётные и служебные
-- ============================================

CREATE TABLE risk_assessment (
    id SERIAL PRIMARY KEY,
    region_id INTEGER NOT NULL REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    risk_value NUMERIC(10,4) NOT NULL CHECK (risk_value >= 0),
    risk_category VARCHAR(50) NOT NULL,
    calc_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (region_id, year_id)
);

CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    operation VARCHAR(20) NOT NULL,
    record_id INTEGER,
    old_value TEXT,
    new_value TEXT,
    user_name VARCHAR(100) DEFAULT CURRENT_USER,
    event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE industry_index_rf (
    id SERIAL PRIMARY KEY,
    activity_code VARCHAR(50) NOT NULL,
    activity_name VARCHAR(300) NOT NULL,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    index_value NUMERIC(10,2) NOT NULL,
    UNIQUE (activity_code, year_id)
);

CREATE TABLE population (
    id SERIAL PRIMARY KEY,
    region_id INTEGER NOT NULL REFERENCES region(id) ON DELETE RESTRICT,
    year_id INTEGER NOT NULL REFERENCES year(id) ON DELETE RESTRICT,
    population INTEGER NOT NULL CHECK (population > 0),
    UNIQUE (region_id, year_id)
);
-- ============================================
-- Индексы для ускорения аналитики
-- ============================================

CREATE INDEX idx_emission_region_year ON emission(region_id, year_id);
CREATE INDEX idx_air_quality_region_year ON air_quality(region_id, year_id);
CREATE INDEX idx_morbidity_region_year ON morbidity(region_id, year_id);
CREATE INDEX idx_industry_region_year ON industry_index(region_id, year_id);
CREATE INDEX idx_risk_region_year ON risk_assessment(region_id, year_id);
CREATE INDEX idx_population_region_year ON population(region_id, year_id);