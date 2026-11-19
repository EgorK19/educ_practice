-- Логическая и демонстрационная схема БД СППР диспетчеризации водоснабжения (ОКВЭД 36)
DROP TABLE IF EXISTS dispatch_assignments CASCADE;
DROP TABLE IF EXISTS emergency_tickets CASCADE;
DROP TABLE IF EXISTS telemetry_readings CASCADE;
DROP TABLE IF EXISTS sensors CASCADE;
DROP TABLE IF EXISTS repair_crews CASCADE;
DROP TABLE IF EXISTS water_nodes CASCADE;

CREATE TABLE water_nodes (
    node_id SERIAL PRIMARY KEY,
    node_code VARCHAR(20) NOT NULL UNIQUE,
    node_name VARCHAR(120) NOT NULL,
    node_type VARCHAR(40) NOT NULL, -- ВЗУ, Станция водоподготовки, ВНС, Магистральный узел
    district VARCHAR(60) NOT NULL,
    social_objects_cnt INTEGER NOT NULL DEFAULT 0 CHECK (social_objects_cnt >= 0),
    nominal_pressure_bar NUMERIC(5,2) NOT NULL CHECK (nominal_pressure_bar > 0)
);

CREATE TABLE sensors (
    sensor_id SERIAL PRIMARY KEY,
    node_id INTEGER NOT NULL REFERENCES water_nodes(node_id) ON DELETE CASCADE,
    sensor_code VARCHAR(30) NOT NULL UNIQUE,
    metric_type VARCHAR(30) NOT NULL, -- pressure_bar, flow_m3h, turbidity_mg_l, chlorine_mg_l
    min_norm NUMERIC(8,3) NOT NULL,
    max_norm NUMERIC(8,3) NOT NULL,
    installed_at DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE telemetry_readings (
    reading_id BIGSERIAL PRIMARY KEY,
    sensor_id INTEGER NOT NULL REFERENCES sensors(sensor_id) ON DELETE CASCADE,
    measured_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metric_value NUMERIC(8,3) NOT NULL,
    is_anomaly BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE repair_crews (
    crew_id SERIAL PRIMARY KEY,
    crew_code VARCHAR(20) NOT NULL UNIQUE,
    specialization VARCHAR(50) NOT NULL, -- АВР сетей, Насосно-энергетическая, КИПиА
    base_district VARCHAR(60) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'available', -- available, busy, shift_off
    eta_base_min INTEGER NOT NULL DEFAULT 20 CHECK (eta_base_min > 0)
);

CREATE TABLE emergency_tickets (
    ticket_id SERIAL PRIMARY KEY,
    node_id INTEGER NOT NULL REFERENCES water_nodes(node_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    incident_type VARCHAR(60) NOT NULL,
    reported_pressure_bar NUMERIC(5,2) NOT NULL,
    flow_drop_pct NUMERIC(5,2) NOT NULL DEFAULT 0,
    affected_consumers INTEGER NOT NULL DEFAULT 0,
    priority_score NUMERIC(5,2),
    severity_level VARCHAR(20) NOT NULL DEFAULT 'NEW', -- CRITICAL, HIGH, MEDIUM, LOW
    status VARCHAR(25) NOT NULL DEFAULT 'open' -- open, assigned, localized, closed
);

CREATE TABLE dispatch_assignments (
    assignment_id SERIAL PRIMARY KEY,
    ticket_id INTEGER NOT NULL UNIQUE REFERENCES emergency_tickets(ticket_id) ON DELETE CASCADE,
    crew_id INTEGER NOT NULL REFERENCES repair_crews(crew_id),
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    dispatcher_login VARCHAR(40) NOT NULL,
    recommended_action TEXT NOT NULL
);
