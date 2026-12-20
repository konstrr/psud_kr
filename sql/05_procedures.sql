-- ============================================
-- 05_procedures.sql
-- Хранимая процедура для пересчёта оценки риска
-- ============================================

CREATE OR REPLACE PROCEDURE recalculate_risk_assessment(
    p_region_id INTEGER,
    p_year_id INTEGER
)
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
    v_risk NUMERIC;
    v_category VARCHAR(50);
BEGIN
    -- 1. Рассчитываем индекс риска через функцию
    v_risk := calculate_risk_index(p_region_id, p_year_id);

    -- 2. Присваиваем категорию
    IF v_risk > 1000 THEN
        v_category := 'Высокий';
    ELSIF v_risk > 500 THEN
        v_category := 'Средний';
    ELSE
        v_category := 'Низкий';
    END IF;

    -- 3. Вставляем или обновляем запись (UPSERT)
    INSERT INTO risk_assessment (region_id, year_id, risk_value, risk_category, calc_date)
    VALUES (p_region_id, p_year_id, v_risk, v_category, CURRENT_TIMESTAMP)
    ON CONFLICT (region_id, year_id)
    DO UPDATE SET
        risk_value = EXCLUDED.risk_value,
        risk_category = EXCLUDED.risk_category,
        calc_date = CURRENT_TIMESTAMP;

    -- 4. Сообщение для отладки
    RAISE NOTICE 'Risk for region_id=%, year_id=%: % (%)', 
        p_region_id, p_year_id, v_risk, v_category;
END;
$$;