-- Контрольные запросы к БД СППР водоснабжения
-- 1. Выборка открытых и назначенных аварийных заявок по убыванию индекса критичности
SELECT t.ticket_id,
       n.node_code,
       n.district,
       n.social_objects_cnt AS soc_obj,
       t.reported_pressure_bar AS p_bar,
       t.priority_score AS score,
       t.severity_level AS severity,
       t.status
FROM emergency_tickets t
JOIN water_nodes n ON n.node_id = t.node_id
ORDER BY t.priority_score DESC;

-- 2. Обновление статуса локализованного инцидента и освобождение сводной статистики по районам
UPDATE emergency_tickets
SET status = 'localized'
WHERE ticket_id = 2;

SELECT n.district,
       COUNT(t.ticket_id) AS tickets_cnt,
       ROUND(AVG(t.priority_score), 1) AS avg_score,
       SUM(t.affected_consumers) AS total_consumers
FROM water_nodes n
LEFT JOIN emergency_tickets t ON t.node_id = n.node_id
GROUP BY n.district
HAVING COUNT(t.ticket_id) > 0
ORDER BY avg_score DESC;
