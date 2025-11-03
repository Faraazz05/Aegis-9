-- Aegis-9 Sample Data for Development & Testing

-- Sample Incidents
INSERT INTO incidents (incident_id, title, description, incident_type, severity, status, location, affected_population, created_by)
VALUES 
  ('INC001', 'Major Power Outage Downtown', 'Large-scale power outage affecting downtown district', 'utility-failure', 'high', 'active', 'Downtown District', 5000, 'system'),
  ('INC002', 'Water Main Burst', 'Significant water main rupture on Main Street', 'infrastructure', 'medium', 'active', 'Main Street', 1000, 'system'),
  ('INC003', 'Traffic Collision Multi-Vehicle', 'Multi-vehicle collision on Highway 101', 'traffic', 'high', 'active', 'Highway 101', 0, 'system');

-- Sample Resources
INSERT INTO resources (resource_id, resource_type, resource_name, quantity, unit, availability_status, current_location, cost_per_unit)
VALUES 
  ('RES001', 'personnel', 'Emergency Responders', 50, 'count', 'available', 'Station A', 75.00),
  ('RES002', 'equipment', 'Generators', 10, 'unit', 'available', 'Warehouse', 500.00),
  ('RES003', 'material', 'Emergency Food Rations', 1000, 'unit', 'available', 'Warehouse', 5.00),
  ('RES004', 'vehicle', 'Rescue Trucks', 15, 'unit', 'available', 'Garage', 0.00),
  ('RES005', 'material', 'Water Bottles', 5000, 'bottle', 'available', 'Warehouse', 1.50);

-- Sample Work Orders for Incident 001
INSERT INTO work_orders (order_id, incident_id, title, description, work_type, status, priority, assigned_team, due_date, estimated_duration)
VALUES 
  ('WO001', 'INC001', 'Assess Power System', 'Initial assessment of electrical systems', 'assessment', 'active', 'critical', 'Team A', '2025-11-02 12:00:00', 30),
  ('WO002', 'INC001', 'Deploy Emergency Generators', 'Deploy backup power to critical infrastructure', 'emergency', 'pending', 'critical', 'Team B', '2025-11-02 14:00:00', 60),
  ('WO003', 'INC001', 'Public Communication', 'Alert residents and provide updates', 'communication', 'active', 'high', 'Team C', '2025-11-02 12:30:00', 120);

-- Sample Work Orders for Incident 002
INSERT INTO work_orders (order_id, incident_id, title, description, work_type, status, priority, assigned_team, due_date, estimated_duration)
VALUES 
  ('WO004', 'INC002', 'Isolate Water Main', 'Cut off flow to affected water main', 'emergency', 'active', 'critical', 'Team D', '2025-11-02 11:00:00', 45),
  ('WO005', 'INC002', 'Distribute Potable Water', 'Provide emergency water supplies', 'supply', 'pending', 'high', 'Team E', '2025-11-02 13:00:00', 180);

-- Sample Work Order Resources
INSERT INTO work_order_resources (work_order_id, resource_id, quantity_needed, quantity_allocated, quantity_used)
VALUES 
  ('WO001', 'RES001', 10, 10, 0),
  ('WO002', 'RES002', 5, 5, 0),
  ('WO002', 'RES004', 8, 8, 0),
  ('WO003', 'RES001', 5, 5, 0),
  ('WO004', 'RES001', 15, 15, 0),
  ('WO005', 'RES003', 500, 500, 0),
  ('WO005', 'RES005', 3000, 3000, 0);

-- Sample Alerts
INSERT INTO alerts (alert_id, alert_type, severity, message, source, related_incident_id, acknowledged)
VALUES 
  ('ALT001', 'system', 'high', 'Power grid voltage drops detected', 'sentinel-agent', 'INC001', FALSE),
  ('ALT002', 'resource', 'medium', 'Generator fuel level at 25%', 'supply-agent', 'INC001', FALSE),
  ('ALT003', 'safety', 'high', 'Hazardous water conditions detected', 'sentinel-agent', 'INC002', FALSE);

-- Sample System Configuration
INSERT INTO system_config (config_key, config_value, config_type, description)
VALUES 
  ('max_incident_response_time', '30', 'integer', 'Maximum response time in minutes'),
  ('alert_notification_channel', 'slack,email,sms', 'string', 'Channels for alert notifications'),
  ('resource_reallocation_threshold', '70', 'integer', 'Threshold percentage for resource reallocation'),
  ('audit_retention_days', '365', 'integer', 'Number of days to retain audit logs');