-- ============================================
-- 03_queries.sql
-- Аналитические запросы (для демонстрации)
-- Не обязательны для инициализации, но используются в курсовой
-- ============================================

-- 1. Топ-10 регионов по выбросам за 2023 год
SELECT r.name AS region, SUM(e.volume_tons) AS total_emission
FROM emission e
JOIN region r ON e.region_id = r.id
JOIN year y ON e.year_id = y.id
WHERE y.year = 2023
GROUP BY r.name
ORDER BY total_emission DESC
LIMIT 10;

-- 2. Регионы с суммой выбросов > 500 000 тонн
SELECT r.name AS region, SUM(e.volume_tons) AS total_emission
FROM emission e
JOIN region r ON e.region_id = r.id
GROUP BY r.name
HAVING SUM(e.volume_tons) > 500000
ORDER BY total_emission DESC;

-- 3. Средняя заболеваемость по классам болезней за 2023 год
SELECT d.name AS disease_class, AVG(m.value) AS avg_value
FROM morbidity m
JOIN disease_class d ON m.disease_class_id = d.id
JOIN year y ON m.year_id = y.id
WHERE y.year = 2023
GROUP BY d.name
ORDER BY avg_value DESC;

-- 4. Вложенный запрос: регионы с заболеваемостью выше средней за 2023 год
SELECT r.name AS region, m.value
FROM morbidity m
JOIN region r ON m.region_id = r.id
JOIN disease_class d ON m.disease_class_id = d.id
JOIN year y ON m.year_id = y.id
WHERE d.name = 'Болезни органов дыхания'
  AND y.year = 2023
  AND m.value > (
      SELECT AVG(m2.value)
      FROM morbidity m2
      JOIN disease_class d2 ON m2.disease_class_id = d2.id
      JOIN year y2 ON m2.year_id = y2.id
      WHERE d2.name = 'Болезни органов дыхания' AND y2.year = 2023
  )
ORDER BY m.value DESC;

-- 5. CTE: сопоставление выбросов и заболеваемости по регионам за 2023 год
WITH emissions AS (
    SELECT region_id, SUM(volume_tons) AS total_emission
    FROM emission
    GROUP BY region_id
),
health AS (
    SELECT region_id, AVG(value) AS avg_morbidity
    FROM morbidity
    GROUP BY region_id
)
SELECT r.name AS region,
       e.total_emission,
       h.avg_morbidity
FROM region r
LEFT JOIN emissions e ON r.id = e.region_id
LEFT JOIN health h ON r.id = h.region_id
ORDER BY e.total_emission DESC NULLS LAST;