-- ============================================
-- 04_functions.sql
-- Пользовательские функции для расчёта риска и рейтинга
-- ============================================

-- ============================================
-- Скалярная функция: расчёт интегрального индекса риска
-- для заданного региона и года
-- ============================================
CREATE OR REPLACE FUNCTION calculate_risk_index(
    p_region_id INTEGER,
    p_year_id INTEGER
)
RETURNS NUMERIC AS $$
DECLARE
    v_emission NUMERIC;
    v_morbidity NUMERIC;
    v_risk NUMERIC;
BEGIN
    -- Суммарные выбросы по региону и году
    SELECT COALESCE(SUM(volume_tons), 0)
    INTO v_emission
    FROM emission
    WHERE region_id = p_region_id AND year_id = p_year_id;

    -- Средняя заболеваемость по региону и году
    SELECT COALESCE(AVG(value), 0)
    INTO v_morbidity
    FROM morbidity
    WHERE region_id = p_region_id AND year_id = p_year_id;

    -- Интегральный риск (эмпирическая формула)
    -- Нормализуем: выбросы в тоннах делим на 1000, заболеваемость делим на 100
    v_risk := (v_emission / 1000.0) + (v_morbidity / 100.0);

    RETURN ROUND(v_risk, 4);
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- Табличная функция: рейтинг регионов по риску за год
-- ============================================
CREATE OR REPLACE FUNCTION get_region_ranking(p_year_id INTEGER)
RETURNS TABLE (
    rank INTEGER,
    region_name VARCHAR,
    risk_value NUMERIC,
    risk_category TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        ROW_NUMBER() OVER (ORDER BY calculate_risk_index(r.id, p_year_id) DESC)::INTEGER AS rank,
        r.name AS region_name,
        calculate_risk_index(r.id, p_year_id) AS risk_value,
        CASE
            WHEN calculate_risk_index(r.id, p_year_id) > 1000 THEN 'Высокий'
            WHEN calculate_risk_index(r.id, p_year_id) > 500 THEN 'Средний'
            ELSE 'Низкий'
        END AS risk_category
    FROM region r
    ORDER BY risk_value DESC;
END;
$$ LANGUAGE plpgsql;