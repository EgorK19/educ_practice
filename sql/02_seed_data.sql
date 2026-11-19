-- Обезличенные учебные данные для проверки операций в СУБД PostgreSQL
INSERT INTO water_nodes (node_code, node_name, node_type, district, social_objects_cnt, nominal_pressure_bar) VALUES
('VNS-01', 'ВНС-1 «Северная»', 'ВНС', 'Северный', 4, 4.20),
('VZU-02', 'ВЗУ-2 «Западный водозабор»', 'ВЗУ', 'Западный', 1, 3.80),
('MAG-03', 'Магистральный узел М-3 (ул. Нагорная)', 'Магистральный узел', 'Центральный', 6, 4.50),
('SVP-04', 'Станция водоподготовки СВП-4', 'Станция водоподготовки', 'Южный', 2, 4.00),
('MAG-05', 'Распределительный узел РУ-5', 'Магистральный узел', 'Восточный', 0, 3.60);

INSERT INTO sensors (node_id, sensor_code, metric_type, min_norm, max_norm, installed_at) VALUES
(1, 'SENS-P-101', 'pressure_bar', 3.50, 5.00, '2025-04-12'),
(1, 'SENS-F-102', 'flow_m3h', 180.00, 420.00, '2025-04-12'),
(3, 'SENS-P-301', 'pressure_bar', 3.80, 5.20, '2025-06-20'),
(4, 'SENS-Q-401', 'turbidity_mg_l', 0.00, 1.50, '2025-08-03'),
(5, 'SENS-P-501', 'pressure_bar', 3.00, 4.50, '2025-09-15');

INSERT INTO telemetry_readings (sensor_id, measured_at, metric_value, is_anomaly) VALUES
(1, '2026-11-25 08:10:00', 2.65, TRUE),
(2, '2026-11-25 08:10:00', 142.00, TRUE),
(3, '2026-11-25 08:15:00', 2.10, TRUE),
(4, '2026-11-25 08:20:00', 0.85, FALSE),
(5, '2026-11-25 08:25:00', 3.25, FALSE);

INSERT INTO repair_crews (crew_code, specialization, base_district, status, eta_base_min) VALUES
('AVR-1', 'АВР сетей', 'Центральный', 'available', 15),
('AVR-2', 'АВР сетей', 'Северный', 'available', 18),
('NEP-1', 'Насосно-энергетическая', 'Северный', 'available', 20),
('KIP-1', 'КИПиА', 'Южный', 'busy', 25);

INSERT INTO emergency_tickets (node_id, created_at, incident_type, reported_pressure_bar, flow_drop_pct, affected_consumers, priority_score, severity_level, status) VALUES
(3, '2026-11-25 08:16:00', 'Прорыв магистрального водовода DN400', 2.10, 48.5, 4200, 91.40, 'CRITICAL', 'assigned'),
(1, '2026-11-25 08:12:00', 'Отказ основного насосного агрегата №2', 2.65, 31.0, 2600, 74.80, 'HIGH', 'assigned'),
(5, '2026-11-25 08:30:00', 'Локальная утечка в запорной камере К-14', 3.25, 9.5, 320, 28.50, 'LOW', 'open');

INSERT INTO dispatch_assignments (ticket_id, crew_id, assigned_at, dispatcher_login, recommended_action) VALUES
(1, 1, '2026-11-25 08:17:30', 'disp_smirnov', 'Переключить питание на обводную линию М-3Б и направить бригаду АВР-1'),
(2, 3, '2026-11-25 08:14:00', 'disp_smirnov', 'Ввести резервный насос НА-3 по АВР и направить бригаду НЭП-1');
