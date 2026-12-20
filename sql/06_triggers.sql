-- ============================================
-- 06_triggers.sql
-- Триггеры для проверки данных и журналирования
-- ============================================

-- ============================================
-- Триггер 1: проверка объёма выбросов (BEFORE INSERT/UPDATE)
-- Отклоняет отрицательные и аномально большие значения
-- ============================================
CREATE OR REPLACE FUNCTION fn_check_emission_volume()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.volume_tons < 0 THEN
        RAISE EXCEPTION 'Объём выбросов не может быть отрицательным: %', NEW.volume_tons;
    END IF;
    IF NEW.volume_tons > 10000000 THEN
    RAISE EXCEPTION 'Объём выбросов % превышает допустимый предел 10 000 000 тонн', NEW.volume_tons;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_emission_volume
BEFORE INSERT OR UPDATE ON emission
FOR EACH ROW
EXECUTE FUNCTION fn_check_emission_volume();

-- ============================================
-- Триггер 2: журналирование изменений risk_assessment (AFTER INSERT/UPDATE)
-- Автоматически пишет запись в audit_log
-- ============================================
CREATE OR REPLACE FUNCTION fn_log_risk_change()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log (table_name, operation, record_id, new_value)
        VALUES ('risk_assessment', 'INSERT', NEW.id,
                CONCAT('region=', NEW.region_id, ', year=', NEW.year_id, ', risk=', NEW.risk_value));
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log (table_name, operation, record_id, old_value, new_value)
        VALUES ('risk_assessment', 'UPDATE', NEW.id,
                CONCAT('risk=', OLD.risk_value, ', cat=', OLD.risk_category),
                CONCAT('risk=', NEW.risk_value, ', cat=', NEW.risk_category));
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_log_risk_change
AFTER INSERT OR UPDATE ON risk_assessment
FOR EACH ROW
EXECUTE FUNCTION fn_log_risk_change();