-- Aegis-9 Database Schema
-- PostgreSQL/SQLite Compatible

-- Incidents Table
CREATE TABLE IF NOT EXISTS incidents (
    id SERIAL PRIMARY KEY,
    incident_id VARCHAR(50) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    incident_type VARCHAR(50),
    severity VARCHAR(20),
    status VARCHAR(20),
    location VARCHAR(255),
    affected_population INT,
    created_by VARCHAR(100),
    assigned_coordinator VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- Work Orders Table
CREATE TABLE IF NOT EXISTS work_orders (
    id SERIAL PRIMARY KEY,
    order_id VARCHAR(50) UNIQUE NOT NULL,
    incident_id VARCHAR(50) NOT NULL,
    title VARCHAR(255),
    description TEXT,
    work_type VARCHAR(50),
    status VARCHAR(20),
    priority VARCHAR(20),
    assigned_to VARCHAR(100),
    assigned_team VARCHAR(100),
    due_date TIMESTAMP,
    estimated_duration INT,
    actual_duration INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (incident_id) REFERENCES incidents(incident_id)
);

-- Resources Table
CREATE TABLE IF NOT EXISTS resources (
    id SERIAL PRIMARY KEY,
    resource_id VARCHAR(50) UNIQUE NOT NULL,
    resource_type VARCHAR(50),
    resource_name VARCHAR(255),
    quantity INT,
    unit VARCHAR(50),
    availability_status VARCHAR(20),
    current_location VARCHAR(255),
    allocated_to VARCHAR(50),
    cost_per_unit DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Work Order Resources (Many-to-Many)
CREATE TABLE IF NOT EXISTS work_order_resources (
    id SERIAL PRIMARY KEY,
    work_order_id VARCHAR(50),
    resource_id VARCHAR(50),
    quantity_needed INT,
    quantity_allocated INT,
    quantity_used INT,
    FOREIGN KEY (work_order_id) REFERENCES work_orders(order_id),
    FOREIGN KEY (resource_id) REFERENCES resources(resource_id)
);

-- Audit Logs Table
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    agent_name VARCHAR(100),
    action VARCHAR(255),
    entity_type VARCHAR(50),
    entity_id VARCHAR(100),
    changes JSONB,
    details TEXT,
    status VARCHAR(20),
    error_message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id VARCHAR(100),
    ip_address VARCHAR(45)
);

-- Agent Decisions Table
CREATE TABLE IF NOT EXISTS agent_decisions (
    id SERIAL PRIMARY KEY,
    decision_id VARCHAR(50) UNIQUE NOT NULL,
    agent_name VARCHAR(100),
    incident_id VARCHAR(50),
    decision_type VARCHAR(50),
    decision_details JSONB,
    reasoning TEXT,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System Configuration Table
CREATE TABLE IF NOT EXISTS system_config (
    id SERIAL PRIMARY KEY,
    config_key VARCHAR(100) UNIQUE NOT NULL,
    config_value TEXT,
    config_type VARCHAR(50),
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Alerts Table
CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    alert_id VARCHAR(50) UNIQUE NOT NULL,
    alert_type VARCHAR(50),
    severity VARCHAR(20),
    message TEXT,
    source VARCHAR(100),
    related_incident_id VARCHAR(50),
    acknowledged BOOLEAN DEFAULT FALSE,
    acknowledged_by VARCHAR(100),
    acknowledged_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Performance
CREATE INDEX idx_incidents_status ON incidents(status);
CREATE INDEX idx_incidents_created_at ON incidents(created_at DESC);
CREATE INDEX idx_work_orders_incident ON work_orders(incident_id);
CREATE INDEX idx_work_orders_status ON work_orders(status);
CREATE INDEX idx_work_orders_assigned_to ON work_orders(assigned_to);
CREATE INDEX idx_resources_availability ON resources(availability_status);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp DESC);
CREATE INDEX idx_audit_logs_agent ON audit_logs(agent_name);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_acknowledged ON alerts(acknowledged);