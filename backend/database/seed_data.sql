-- ============================================================================
-- AEGIS-9 Seed Data
-- Development & Testing Data for Multi-Agent System
-- 
-- This file populates the database with realistic test data for:
-- - Sample incidents (power outages, infrastructure failures)
-- - Response crews with qualifications
-- - Work orders with procedures
-- - Equipment reservations
-- - Audit trail entries
-- 
-- Author: AEGIS-9 Development Team
-- Version: 1.0.0
-- Last Updated: October 29, 2025
-- ============================================================================

-- ============================================================================
-- CREWS - Response Teams
-- ============================================================================

-- Crew 1: Electrical Team Alpha (High Experience)
INSERT INTO crews (
    id, crew_number, name, crew_chief, crew_chief_badge, crew_chief_contact,
    crew_size, status, shift_type, experience_level, years_experience,
    skills, certifications, home_base, current_location,
    current_latitude, current_longitude, primary_contact,
    hours_worked_today, sla_compliance_rate, reliability_score,
    is_active, created_at
) VALUES (
    '11111111-1111-1111-1111-111111111111',
    'TEAM-ALPHA',
    'Electrical Team Alpha',
    'Rodriguez, M.',
    '1305',
    '+1-555-0101',
    3,
    'available',
    'day',
    'senior',
    8.5,
    '["electrical", "mv_qualified", "substation_work", "emergency_response"]',
    '{"electrician_license": {"number": "EL-47829", "expires": "2026-06-15"}, "mv_qualified": {"level": "35kV", "expires": "2026-03-10"}, "osha_30": {"issued": "2022-01-20"}, "arc_flash": {"level": "40 cal/cm²", "expires": "2025-12-31"}}',
    'Operations Center West',
    'Near Substation SS-47',
    37.7749,
    -122.4194,
    '+1-555-0101',
    2.5,
    98.5,
    97.8,
    1,
    '2025-01-15 08:00:00'
);

-- Crew 2: Mechanical Team Bravo (Medium Experience)
INSERT INTO crews (
    id, crew_number, name, crew_chief, crew_chief_badge, crew_chief_contact,
    crew_size, status, shift_type, experience_level, years_experience,
    skills, certifications, home_base, current_location,
    current_latitude, current_longitude, primary_contact,
    hours_worked_today, sla_compliance_rate, reliability_score,
    is_active, created_at
) VALUES (
    '22222222-2222-2222-2222-222222222222',
    'TEAM-BRAVO',
    'Mechanical Team Bravo',
    'Chen, L.',
    '1422',
    '+1-555-0102',
    4,
    'available',
    'day',
    'journeyman',
    5.2,
    '["mechanical", "hvac", "plumbing", "inspection"]',
    '{"mechanical_license": {"number": "MC-38291", "expires": "2026-08-20"}, "hvac_certification": {"expires": "2026-04-15"}, "confined_space": {"issued": "2024-03-10"}}',
    'Operations Center East',
    'Downtown Depot',
    37.7849,
    -122.4094,
    '+1-555-0102',
    1.0,
    95.2,
    96.5,
    1,
    '2025-02-01 08:00:00'
);

-- Crew 3: Emergency Response Team Charlie (Expert)
INSERT INTO crews (
    id, crew_number, name, crew_chief, crew_chief_badge, crew_chief_contact,
    crew_size, status, shift_type, experience_level, years_experience,
    skills, certifications, home_base, current_location,
    current_latitude, current_longitude, primary_contact,
    hours_worked_today, sla_compliance_rate, reliability_score,
    is_active, created_at
) VALUES (
    '33333333-3333-3333-3333-333333333333',
    'TEAM-CHARLIE',
    'Emergency Response Team Charlie',
    'Johnson, K.',
    '1089',
    '+1-555-0103',
    5,
    'on_call',
    'on_call',
    'expert',
    12.0,
    '["emergency_response", "hazmat", "confined_space", "safety", "electrical", "mechanical"]',
    '{"hazmat_technician": {"level": "Technician", "expires": "2026-05-30"}, "confined_space": {"issued": "2023-06-15"}, "incident_commander": {"level": "IC-2", "expires": "2027-01-10"}, "first_aid": {"expires": "2026-09-20"}}',
    'Emergency Operations Center',
    'EOC Standby',
    37.7650,
    -122.4300,
    '+1-555-0103',
    0.0,
    99.1,
    99.5,
    1,
    '2025-01-10 00:00:00'
);

-- Crew 4: Civil Infrastructure Team Delta
INSERT INTO crews (
    id, crew_number, name, crew_chief, crew_chief_badge, crew_chief_contact,
    crew_size, status, shift_type, experience_level, years_experience,
    skills, certifications, home_base, current_location,
    current_latitude, current_longitude, primary_contact,
    hours_worked_today, sla_compliance_rate, reliability_score,
    is_active, created_at
) VALUES (
    '44444444-4444-4444-4444-444444444444',
    'TEAM-DELTA',
    'Civil Infrastructure Team Delta',
    'Martinez, A.',
    '1567',
    '+1-555-0104',
    3,
    'assigned',
    'day',
    'senior',
    9.0,
    '["civil", "structural_inspection", "heavy_equipment", "safety"]',
    '{"civil_engineering": {"license": "CE-29384", "expires": "2027-03-15"}, "bridge_inspection": {"expires": "2026-11-20"}, "crane_operations": {"issued": "2023-08-10"}}',
    'Infrastructure Yard',
    'Bridge Inspection Site',
    37.7950,
    -122.3950,
    '+1-555-0104',
    4.5,
    97.3,
    98.0,
    1,
    '2025-01-20 08:00:00'
);

-- ============================================================================
-- INCIDENTS - Sample Emergency Incidents
-- ============================================================================

-- Incident 1: Transformer Failure (Critical)
INSERT INTO incidents (
    id, incident_number, incident_type, status, severity, priority,
    risk_score, confidence_level, title, description,
    location, latitude, longitude, affected_area, affected_population,
    detected_at, source, requires_approval, created_by,
    sop_references, compliance_standards, created_at
) VALUES (
    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
    'INC-2025-1029-001',
    'transformer_failure',
    'triaged',
    'immediate',
    'critical',
    87.5,
    0.92,
    'Transformer T-47 Overheating - Substation SS-12',
    'Thermal camera detected transformer T-47 operating at 95°C (normal: 65°C). Oil temperature rising steadily. Possible insulation failure. 2,400 customers affected in downtown commercial district.',
    'Substation SS-12, 1234 Industrial Blvd',
    37.7749,
    -122.4194,
    'Downtown Commercial District',
    2400,
    '2025-10-29 09:15:00',
    'SCADA Monitoring System',
    1,
    'sentinel',
    '[{"document": "MA-101", "section": "3.4", "title": "Transformer Isolation Procedures"}]',
    '["NERC", "OSHA", "EPA"]',
    '2025-10-29 09:15:00'
);

-- Incident 2: Water Main Break (High Priority)
INSERT INTO incidents (
    id, incident_number, incident_type, status, severity, priority,
    risk_score, confidence_level, title, description,
    location, latitude, longitude, affected_area, affected_population,
    detected_at, source, requires_approval, created_by,
    sop_references, compliance_standards, created_at
) VALUES (
    'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
    'INC-2025-1029-002',
    'water_main_break',
    'new',
    'priority',
    'high',
    72.3,
    0.88,
    'Water Main Break - Oak Street & 5th Avenue',
    'Major water main rupture reported at intersection. Estimated 500 GPM flow. Street flooding observed. Traffic disruption. No contamination detected.',
    'Oak Street & 5th Avenue',
    37.7650,
    -122.4300,
    'Residential District 3',
    850,
    '2025-10-29 10:30:00',
    'Emergency 911 Call',
    0,
    'sentinel',
    '[{"document": "Water Infrastructure SOP", "section": "2.1", "title": "Main Break Response"}]',
    '["EPA", "OSHA"]',
    '2025-10-29 10:30:00'
);

-- Incident 3: Power Outage (Medium Priority)
INSERT INTO incidents (
    id, incident_number, incident_type, status, severity, priority,
    risk_score, confidence_level, title, description,
    location, latitude, longitude, affected_area, affected_population,
    detected_at, source, requires_approval, created_by,
    sop_references, compliance_standards, created_at
) VALUES (
    'cccccccc-cccc-cccc-cccc-cccccccccccc',
    'INC-2025-1029-003',
    'power_outage',
    'approved',
    'priority',
    'medium',
    65.0,
    0.85,
    'Power Outage - Residential Sector 7-B',
    'Distribution feeder F-23 offline. Circuit breaker tripped. Cause under investigation. 145 residential customers without power.',
    'Sector 7-B Distribution Network',
    37.7850,
    -122.4100,
    'Residential Sector 7-B',
    145,
    '2025-10-29 08:45:00',
    'AMI Smart Meters',
    0,
    'sentinel',
    '[{"document": "Distribution Restoration", "section": "4.2", "title": "Feeder Isolation"}]',
    '["NERC"]',
    '2025-10-29 08:45:00'
);

-- ============================================================================
-- WORK ORDERS - Task Assignments
-- ============================================================================

-- Work Order 1: Transformer Inspection (for Incident 1)
INSERT INTO work_orders (
    id, work_order_number, incident_id, work_order_type, status, priority,
    safety_level, title, description, estimated_duration,
    location, latitude, longitude, target_completion,
    steps, resources_needed, safety_checklist, verification_checklist,
    sop_references, created_by, created_at
) VALUES (
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'WO-2025-0001',
    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
    'inspection',
    'approved',
    'immediate',
    'high',
    'Transformer T-47 Thermal Inspection & Assessment',
    'Conduct thermal imaging inspection of transformer T-47. Assess oil temperature, insulation condition, and load capacity. Determine if immediate isolation required.',
    120,
    'Substation SS-12, Transformer Bay T-47',
    37.7749,
    -122.4194,
    '2025-10-29 13:00:00',
    '[{"step_number": 1, "action": "Conduct safety briefing and don required PPE", "duration": 15}, {"step_number": 2, "action": "Perform thermal imaging scan of transformer external surfaces", "duration": 30}, {"step_number": 3, "action": "Check oil temperature gauge readings", "duration": 15}, {"step_number": 4, "action": "Inspect cooling system operation", "duration": 20}, {"step_number": 5, "action": "Document findings with photos and temperature readings", "duration": 25}, {"step_number": 6, "action": "Report assessment to operations center", "duration": 15}]',
    '{"crew": {"required_qualifications": ["electrician_license", "mv_qualified"], "composition": "1 electrician + 2 lineworkers", "estimated_crew_size": 3}, "equipment": [{"type": "thermal_camera", "quantity": 1}, {"type": "voltage_detector", "quantity": 1}, {"type": "safety_cones", "quantity": 6}], "materials": []}',
    '{"required_ppe": [{"item": "Arc flash suit", "rating": "40 cal/cm²"}, {"item": "Class 2 rubber gloves", "rating": "17kV"}, {"item": "Hard hat with face shield"}], "hazard_warnings": ["DANGER: LETHAL VOLTAGE - Maintain safe distance", "WARNING: Hot surfaces - thermal imaging required"], "environmental_controls": {"weather_restrictions": "No work in rain/lightning"}}',
    '[{"item": "Thermal imaging completed", "verified": false}, {"item": "Oil temperature readings documented", "verified": false}, {"item": "Cooling system assessed", "verified": false}, {"item": "Report submitted to ops center", "verified": false}]',
    '[{"document": "MA-101", "section": "3.4", "title": "Substation Equipment Inspection"}]',
    'planner',
    '2025-10-29 09:30:00'
);

-- Work Order 2: Water Main Isolation (for Incident 2)
INSERT INTO work_orders (
    id, work_order_number, incident_id, work_order_type, status, priority,
    safety_level, title, description, estimated_duration,
    location, latitude, longitude, target_completion,
    steps, resources_needed, safety_checklist, verification_checklist,
    sop_references, created_by, created_at
) VALUES (
    'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee',
    'WO-2025-0002',
    'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
    'repair',
    'assigned',
    'high',
    'medium',
    'Water Main Isolation & Traffic Control',
    'Isolate ruptured 16-inch water main at Oak & 5th. Establish traffic control. Coordinate with police for road closure. Begin excavation preparation.',
    180,
    'Oak Street & 5th Avenue Intersection',
    37.7650,
    -122.4300,
    '2025-10-29 16:00:00',
    '[{"step_number": 1, "action": "Establish work zone and traffic control", "duration": 30}, {"step_number": 2, "action": "Locate and close upstream isolation valve V-287", "duration": 45}, {"step_number": 3, "action": "Close downstream isolation valve V-291", "duration": 30}, {"step_number": 4, "action": "Verify water flow stopped", "duration": 15}, {"step_number": 5, "action": "Mark excavation area per utility locates", "duration": 30}, {"step_number": 6, "action": "Report isolation complete to dispatch", "duration": 10}]',
    '{"crew": {"required_qualifications": ["water_systems", "confined_space"], "composition": "1 supervisor + 3 workers", "estimated_crew_size": 4}, "equipment": [{"type": "valve_key_16in", "quantity": 1}, {"type": "traffic_cones", "quantity": 20}, {"type": "barricades", "quantity": 8}], "materials": [], "support_services": [{"service": "police_traffic_control", "contact": "555-0911"}]}',
    '{"required_ppe": [{"item": "High-visibility vest"}, {"item": "Hard hat"}, {"item": "Steel-toe boots"}, {"item": "Safety glasses"}], "hazard_warnings": ["Traffic hazard - flaggers required", "Trench collapse risk - do not enter excavation"], "environmental_controls": {"traffic_plan": "Road closure approved Oak St between 4th-6th Ave"}}',
    '[{"item": "Work zone established with traffic control", "verified": false}, {"item": "Upstream valve V-287 closed", "verified": false}, {"item": "Downstream valve V-291 closed", "verified": false}, {"item": "Water flow verified stopped", "verified": false}]',
    '[{"document": "Water Main Emergency Response", "section": "2.1", "title": "Main Break Isolation Procedure"}]',
    'planner',
    '2025-10-29 10:45:00'
);

-- ============================================================================
-- RESERVATIONS - Equipment & Material Allocations
-- ============================================================================

-- Reservation 1: Thermal Camera for WO-0001
INSERT INTO reservations (
    id, reservation_number, resource_type, item_id, item_name,
    quantity, unit, work_order_id, status, priority, is_critical,
    reserved_at, needed_by, required_until,
    pickup_location, procurement_method, total_cost, fema_eligible,
    reserved_by, created_at
) VALUES (
    'ffffffff-ffff-ffff-ffff-ffffffffffff',
    'RES-2025-1029-001',
    'specialized_equipment',
    'THERM-CAM-12',
    'FLIR E75 Thermal Imaging Camera',
    1,
    'unit',
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'reserved',
    'immediate',
    1,
    '2025-10-29 09:35:00',
    '2025-10-29 11:00:00',
    '2025-10-29 13:30:00',
    'Equipment Yard, Building A, Bay 3, Shelf 2B',
    'inventory',
    0.00,
    1,
    'supply',
    '2025-10-29 09:35:00'
);

-- Reservation 2: Voltage Detector for WO-0001
INSERT INTO reservations (
    id, reservation_number, resource_type, item_id, item_name,
    quantity, unit, work_order_id, status, priority, is_critical,
    reserved_at, needed_by, required_until,
    pickup_location, procurement_method, total_cost, fema_eligible,
    reserved_by, created_at
) VALUES (
    'gggggggg-gggg-gggg-gggg-gggggggggggg',
    'RES-2025-1029-002',
    'equipment',
    'VOLT-DET-08',
    'High Voltage Detector 35kV',
    1,
    'unit',
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'reserved',
    'immediate',
    1,
    '2025-10-29 09:35:00',
    '2025-10-29 11:00:00',
    '2025-10-29 13:30:00',
    'Equipment Yard, Building A, Bay 1',
    'inventory',
    0.00,
    1,
    'supply',
    '2025-10-29 09:35:00'
);

-- Reservation 3: Valve Key for WO-0002
INSERT INTO reservations (
    id, reservation_number, resource_type, item_id, item_name,
    quantity, unit, work_order_id, status, priority, is_critical,
    reserved_at, needed_by, required_until,
    pickup_location, procurement_method, rental_rate, total_cost, fema_eligible,
    reserved_by, created_at
) VALUES (
    'hhhhhhhh-hhhh-hhhh-hhhh-hhhhhhhhhhhh',
    'RES-2025-1029-003',
    'tool',
    'VALVE-KEY-16',
    '16-inch Water Valve Operating Key',
    1,
    'unit',
    'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee',
    'reserved',
    'high',
    1,
    '2025-10-29 10:50:00',
    '2025-10-29 12:00:00',
    '2025-10-29 17:00:00',
    'Water Operations Center, Tool Room',
    'inventory',
    0.00,
    0.00,
    1,
    'supply',
    '2025-10-29 10:50:00'
);

-- Reservation 4: Traffic Control Equipment for WO-0002
INSERT INTO reservations (
    id, reservation_number, resource_type, item_name,
    quantity, unit, work_order_id, status, priority, is_critical,
    reserved_at, needed_by, required_until,
    pickup_location, procurement_method, total_cost, fema_eligible,
    reserved_by, created_at
) VALUES (
    'iiiiiiii-iiii-iiii-iiii-iiiiiiiiiiii',
    'RES-2025-1029-004',
    'safety_equipment',
    'Traffic Cone & Barricade Kit',
    1,
    'kit',
    'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee',
    'reserved',
    'high',
    1,
    '2025-10-29 10:50:00',
    '2025-10-29 12:00:00',
    '2025-10-29 17:00:00',
    'Water Operations Center, Vehicle Bay 2',
    'inventory',
    0.00,
    1,
    'supply',
    '2025-10-29 10:50:00'
);

-- ============================================================================
-- AUDIT LOGS - Sample Event Trail
-- ============================================================================

-- Audit 1: Incident Detection
INSERT INTO audit_logs (
    id, audit_id, timestamp, agent_name, action_type, action_description,
    resource_type, resource_id, incident_id,
    decision_rationale, decision_confidence, confidence_level,
    sop_references, compliance_check_result,
    severity
) VALUES (
    'jjjjjjjj-jjjj-jjjj-jjjj-jjjjjjjjjjjj',
    'AUD-2025-1029-091500-001',
    '2025-10-29 09:15:00',
    'sentinel',
    'incident_detected',
    'Transformer T-47 thermal anomaly detected by SCADA monitoring. Temperature reading: 95°C (30°C above normal operating range).',
    'incident',
    'INC-2025-1029-001',
    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
    'SCADA alert triggered automatic thermal monitoring protocol. Historical data shows steady temperature increase over past 2 hours (65°C → 75°C → 85°C → 95°C). Pattern consistent with insulation degradation or cooling system failure per MA-101 Section 3.2 diagnostic criteria.',
    0.92,
    'high',
    '[{"document": "MA-101", "section": "3.2", "title": "Transformer Temperature Monitoring"}]',
    1,
    'critical'
);

-- Audit 2: Incident Triage
INSERT INTO audit_logs (
    id, audit_id, timestamp, agent_name, action_type, action_description,
    resource_type, resource_id, incident_id,
    decision_rationale, decision_confidence, confidence_level,
    key_factors, sop_references, compliance_check_result,
    severity
) VALUES (
    'kkkkkkkk-kkkk-kkkk-kkkk-kkkkkkkkkkkk',
    'AUD-2025-1029-091800-001',
    '2025-10-29 09:18:00',
    'sentinel',
    'incident_triaged',
    'Incident INC-2025-1029-001 assessed using WHO ERF multi-criteria risk scoring. Risk score: 87.5 (IMMEDIATE severity). 2,400 customers affected in critical commercial district.',
    'incident',
    'INC-2025-1029-001',
    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
    'Risk assessment: Impact Scope (40%) = 38/40 [2,400 customers, commercial district critical load]; Time Criticality (30%) = 28/30 [temperature rising 5°C/hour, estimated 60 min to critical failure]; Safety (20%) = 16/20 [oil fire risk if temperature exceeds 105°C]; Resource Complexity (10%) = 6/10 [standard substation access, specialized thermal equipment required]. Total: 87.5/100 → IMMEDIATE severity per WHO ERF 2.1 grading.',
    0.92,
    'high',
    '[{"factor": "Impact Scope", "weight": 40, "value": "38/40", "rationale": "2,400 customers, commercial critical load"}, {"factor": "Time Criticality", "weight": 30, "value": "28/30", "rationale": "60 min to critical failure"}, {"factor": "Safety Implications", "weight": 20, "value": "16/20", "rationale": "Oil fire risk above 105°C"}, {"factor": "Resource Complexity", "weight": 10, "value": "6/10", "rationale": "Specialized equipment required"}]',
    '[{"document": "WHO ERF 2.1", "section": "3.1", "title": "Multi-Criteria Risk Assessment"}, {"document": "MA-101", "section": "3.4", "title": "Transformer Emergency Response"}]',
    1,
    'critical'
);

-- Audit 3: Work Order Creation
INSERT INTO audit_logs (
    id, audit_id, timestamp, agent_name, action_type, action_description,
    resource_type, resource_id, incident_id, work_order_id,
    decision_rationale, sop_references, compliance_check_result,
    severity
) VALUES (
    'llllllll-llll-llll-llll-llllllllllll',
    'AUD-2025-1029-093000-001',
    '2025-10-29 09:30:00',
    'planner',
    'work_order_created',
    'Work order WO-2025-0001 generated for transformer thermal inspection. Template: Inspection. Estimated duration: 120 minutes. Safety level: HIGH.',
    'work_order',
    'WO-2025-0001',
    'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'Applied Inspection template per MA-101 Section 3.4 transformer diagnostic procedures. Generated 6-step procedure with thermal imaging, oil temperature verification, cooling system assessment. Safety requirements: Arc flash PPE (40 cal/cm²), voltage detection, safe distance protocols per IEEE 1584. Resource requirements: 3-person crew (MV-qualified electrician + 2 lineworkers), FLIR thermal camera, voltage detector.',
    '[{"document": "MA-101", "section": "3.4", "title": "Transformer Diagnostic Procedures"}, {"document": "IEEE 1584", "section": "5.2", "title": "Arc Flash PPE Requirements"}, {"document": "OSHA 1910.269", "section": "l", "title": "Working on Energized Equipment"}]',
    1,
    'high'
);

-- Audit 4: Resource Reservation
INSERT INTO audit_logs (
    id, audit_id, timestamp, agent_name, action_type, action_description,
    resource_type, resource_id, work_order_id,
    decision_rationale, compliance_check_result, cost_impact, fema_eligible,
    severity
) VALUES (
    'mmmmmmmm-mmmm-mmmm-mmmm-mmmmmmmmmmmm',
    'AUD-2025-1029-093500-001',
    '2025-10-29 09:35:00',
    'supply',
    'resource_reserved',
    'Reserved thermal camera THERM-CAM-12 and voltage detector VOLT-DET-08 for work order WO-2025-0001. Both items available in inventory, no procurement required.',
    'equipment',
    'RES-2025-1029-001',
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'Work order requires thermal imaging capability for safe transformer assessment per MA-101. FLIR E75 (THERM-CAM-12) meets temperature range requirement (-20°C to 650°C) and has valid calibration (last: 2025-08-15). High voltage detector (VOLT-DET-08) rated for 35kV exceeds transformer voltage (12.47kV). Both items available in Equipment Yard Building A, estimated pickup time 11:00 AM.',
    1,
    0.00,
    1,
    'medium'
);

-- Audit 5: Crew Assignment
INSERT INTO audit_logs (
    id, audit_id, timestamp, agent_name, action_type, action_description,
    resource_type, resource_id, work_order_id,
    decision_rationale, decision_confidence, key_factors,
    sop_references, compliance_check_result,
    severity
) VALUES (
    'nnnnnnnn-nnnn-nnnn-nnnn-nnnnnnnnnnnn',
    'AUD-2025-1029-100000-001',
    '2025-10-29 10:00:00',
    'scheduler',
    'crew_assigned',
    'Assigned Electrical Team Alpha (TEAM-ALPHA) to work order WO-2025-0001. Crew chief: Rodriguez, M. Scheduled start: 11:00 AM.',
    'crew',
    'TEAM-ALPHA',
    'dddddddd-dddd-dddd-dddd-dddddddddddd',
    'Scheduler constraint-satisfaction optimization selected Team Alpha based on: (1) Travel Time (40%): 15 minutes from current location → score 37/40; (2) Workload (30%): 2.5 hours worked today → low fatigue → score 27/30; (3) Experience (20%): Senior level with MV qualification → score 20/20; (4) Availability (10%): Available now → score 10/10. Total suitability: 94/100. Crew meets all required qualifications: electrician_license ✓, mv_qualified ✓, arc_flash_trained ✓. SLA compliance: 11:00 start + 2hr work + 15min travel = 13:15 completion vs 13:00 target (15min buffer acceptable per APPA Section 4.2).',
    0.94,
    '[{"factor": "Travel Time", "weight": 40, "value": "15 minutes", "score": "37/40"}, {"factor": "Workload", "weight": 30, "value": "2.5 hrs today", "score": "27/30"}, {"factor": "Experience", "weight": 20, "value": "Senior MV-qualified", "score": "20/20"}, {"factor": "Availability", "weight": 10, "value": "Available now", "score": "10/10"}]',
    '[{"document": "APPA Best Practices", "section": "4.2", "title": "Crew Assignment Optimization"}, {"document": "Scheduler SLA Guidelines", "section": "2.1", "title": "Priority-Based Scheduling"}]',
    1,
    'high'
);

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

-- Seed data loaded successfully
-- Contains realistic emergency scenarios for development and testing
-- Data includes: 4 crews, 3 incidents, 2 work orders, 4 reservations, 5 audit entries
-- End of seed_data.sql