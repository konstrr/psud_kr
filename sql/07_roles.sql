-- ============================================
-- 07_roles.sql
-- Роли, тестовые пользователи и привилегии
-- ============================================

-- ============================================
-- Прикладные роли (NOLOGIN — без входа)
-- ============================================
CREATE ROLE analyst NOLOGIN;
CREATE ROLE regional_inspector NOLOGIN;
CREATE ROLE admin_app NOLOGIN;

-- ============================================
-- Привилегии для роли analyst (аналитик)
-- Только чтение + выполнение функций расчёта
-- ============================================
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analyst;
GRANT EXECUTE ON FUNCTION calculate_risk_index(INTEGER, INTEGER) TO analyst;
GRANT EXECUTE ON FUNCTION get_region_ranking(INTEGER) TO analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analyst;

-- Явный отзыв прав на изменение данных
REVOKE INSERT, UPDATE, DELETE ON emission FROM analyst;
REVOKE INSERT, UPDATE, DELETE ON air_quality FROM analyst;
REVOKE INSERT, UPDATE, DELETE ON morbidity FROM analyst;
REVOKE INSERT, UPDATE, DELETE ON industry_index FROM analyst;
REVOKE INSERT, UPDATE, DELETE ON risk_assessment FROM analyst;
REVOKE SELECT ON audit_log FROM analyst;
REVOKE EXECUTE ON PROCEDURE recalculate_risk_assessment(INTEGER, INTEGER) FROM analyst;

-- ============================================
-- Привилегии для роли regional_inspector (инспектор)
-- Чтение + выполнение функций + процедура пересчёта
-- ============================================
GRANT SELECT ON ALL TABLES IN SCHEMA public TO regional_inspector;
GRANT EXECUTE ON FUNCTION calculate_risk_index(INTEGER, INTEGER) TO regional_inspector;
GRANT EXECUTE ON FUNCTION get_region_ranking(INTEGER) TO regional_inspector;
GRANT EXECUTE ON PROCEDURE recalculate_risk_assessment(INTEGER, INTEGER) TO regional_inspector;

-- Отзыв прямых прав на изменение таблиц
REVOKE INSERT, UPDATE, DELETE ON emission FROM regional_inspector;
REVOKE INSERT, UPDATE, DELETE ON air_quality FROM regional_inspector;
REVOKE INSERT, UPDATE, DELETE ON morbidity FROM regional_inspector;
REVOKE INSERT, UPDATE, DELETE ON industry_index FROM regional_inspector;
REVOKE INSERT, UPDATE, DELETE ON risk_assessment FROM regional_inspector;
REVOKE SELECT ON audit_log FROM regional_inspector;

-- ============================================
-- Привилегии для роли admin_app (администратор)
-- Полный доступ
-- ============================================
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO admin_app;
GRANT EXECUTE ON ALL PROCEDURES IN SCHEMA public TO admin_app;
GRANT CREATE ON SCHEMA public TO admin_app;

-- ============================================
-- Тестовые пользователи
-- ============================================
CREATE USER test_analyst WITH PASSWORD 'test_pass_analyst';
CREATE USER test_inspector WITH PASSWORD 'test_pass_inspector';
CREATE USER test_admin WITH PASSWORD 'test_pass_admin';

-- Назначение ролей пользователям
GRANT analyst TO test_analyst;
GRANT regional_inspector TO test_inspector;
GRANT admin_app TO test_admin;