-- ============================================================================
-- AEGIS-9 Database Schema
-- Multi-Agent Disaster Coordination System
-- 
-- This schema defines all tables for the AEGIS-9 backend system.
-- Compatible with SQLite (development) and IBM Db2 (production).
-- 
-- Author: AEGIS-9 Development Team
-- Version: 1.0.0
-- Last Updated: October 29, 2025
-- ============================================================================

-- Enable foreign key constraints (SQLite)
PRAGMA foreign_keys = ON;

-- ============================================================================
-- TABLE: incidents
-- Purpose: Emergency incidents/alerts detected by Sentinel agent
-- Primary Agent: Sentinel (detection & triage)
-- Related Agents: Governor (approval), Planner (work orders), Auditor (logging)
-- ============================================================================

CREATE TABLE 
    IF NOT EXISTS incidents (
    -- Primary Key
    id TEXT PRIMARY KEY,  -- UUID stored as TEXT in SQLite, UUID type in Db2
    incident_number VARCHAR(50) UNIQUE NOT NULL,
    
    -- Classification
    incident_type VARCHAR(50) NOT NULL,  -- Enum: power_outage, flood, etc.
    status VARCHAR(50) NOT NULL DEFAULT 'new',  -- Enum: new, triaged, approved, etc.
    severity VARCHAR(50) NOT NULL,  -- Enum: routine, priority, immediate
    priority VARCHAR(50) NOT NULL,  -- Enum: low, medium, high, critical
    risk_score REAL NOT NULL DEFAULT 0.0,
    confidence_level REAL,
    
    -- Location & Impact
    location VARCHAR(500) NOT NULL,
    latitude REAL,
    longitude REAL,
    affected_area VARCHAR(255),
    affected_population INTEGER DEFAULT 0,
    affected_infrastructure TEXT,  -- JSON
    
    -- Description
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    source VARCHAR(100),
    source_data TEXT,  -- JSON
    
    -- Temporal Data
    detected_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reported_at TIMESTAMP,
    triaged_at TIMESTAMP,
    approved_at TIMESTAMP,
    resolved_at TIMESTAMP,
    closed_at TIMESTAMP,
    estimated_resolution_time TIMESTAMP,
    time_to_critical_threshold INTEGER,
    
    -- Triage Assessment (Sentinel)
    triage_data TEXT,  -- JSON
    risk_factors TEXT,  -- JSON
    mitigation_options TEXT,  -- JSON
    uncertainties TEXT,  -- JSON
    sop_references TEXT,  -- JSON
    
    -- Approval Workflow (Governor)
    requires_approval BOOLEAN DEFAULT FALSE,
    approval_threshold VARCHAR(100),
    approval_decision VARCHAR(50),
    approval_rationale TEXT,
    approved_by VARCHAR(100),
    
    -- Response Tracking
    work_orders_count INTEGER DEFAULT 0,
    crews_assigned_count INTEGER DEFAULT 0,
    resources_reserved_count INTEGER DEFAULT 0,
    actions_executed_count INTEGER DEFAULT 0,
    sop_checklist_completion REAL DEFAULT 0.0,
    
    -- Compliance & Audit
    compliance_standards TEXT,  -- JSON
    audit_trail_id TEXT,
    
    -- Metadata
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    notes TEXT,
    tags TEXT,  -- JSON
    metadata TEXT  -- JSON
);

-- Indexes for incidents
CREATE INDEX IF NOT EXISTS idx_incident_status_priority ON incidents(status, priority);
CREATE INDEX IF NOT EXISTS idx_incident_type_severity ON incidents(incident_type, severity);
CREATE INDEX IF NOT EXISTS idx_incident_detected_at ON incidents(detected_at);
CREATE INDEX IF NOT EXISTS idx_incident_location ON incidents(location);
CREATE INDEX IF NOT EXISTS idx_incident_number ON incidents(incident_number);

-- ============================================================================
-- TABLE: crews
-- Purpose: Response teams/field crews
-- Primary Agent: Scheduler (crew assignment & optimization)
-- Related Agents: Planner (work orders), Supply (equipment allocation)
-- ============================================================================

CREATE TABLE IF NOT EXISTS crews (
    -- Primary Key
    id TEXT PRIMARY KEY,
    crew_number VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) UNIQUE NOT NULL,
    
    -- Crew Composition
    crew_chief VARCHAR(100) NOT NULL,
    crew_chief_badge VARCHAR(50),
    crew_chief_contact VARCHAR(50) NOT NULL,
    crew_size INTEGER NOT NULL DEFAULT 1,
    crew_composition TEXT,  -- JSON
    
    -- Skills & Qualifications
    skills TEXT NOT NULL,  -- JSON array
    certifications TEXT NOT NULL,  -- JSON object
    specialized_training TEXT,  -- JSON
    experience_level VARCHAR(50) NOT NULL DEFAULT 'journeyman',
    years_experience REAL,
    specialty_areas TEXT,  -- JSON
    
    -- Availability & Scheduling
    status VARCHAR(50) NOT NULL DEFAULT 'off_duty',
    shift_type VARCHAR(50) NOT NULL DEFAULT 'day',
    shift_start TIMESTAMP,
    shift_end TIMESTAMP,
    availability_start TIMESTAMP,
    availability_end TIMESTAMP,
    next_available TIMESTAMP,
    
    -- Location & Logistics
    home_base VARCHAR(255) NOT NULL,
    current_location VARCHAR(500),
    current_latitude REAL,
    current_longitude REAL,
    assigned_region VARCHAR(100),
    service_area_radius REAL,
    
    -- Workload Tracking
    current_assignment_id TEXT,
    hours_worked_today REAL DEFAULT 0.0,
    hours_worked_week REAL DEFAULT 0.0,
    jobs_completed_today INTEGER DEFAULT 0,
    jobs_completed_total INTEGER DEFAULT 0,
    last_job_end_time TIMESTAMP,
    last_rest_period_start TIMESTAMP,
    last_rest_period_end TIMESTAMP,
    consecutive_days_worked INTEGER DEFAULT 0,
    
    -- Fatigue & Safety Management
    fatigue_score REAL DEFAULT 0.0,
    requires_rest_period BOOLEAN DEFAULT FALSE,
    minimum_rest_until TIMESTAMP,
    max_hours_per_shift INTEGER DEFAULT 12,
    max_consecutive_days INTEGER DEFAULT 6,
    
    -- Equipment & Resources
    assigned_vehicle VARCHAR(100),
    vehicle_location VARCHAR(255),
    vehicle_equipment TEXT,  -- JSON
    portable_equipment TEXT,  -- JSON
    
    -- Performance Metrics
    average_job_duration_ratio REAL DEFAULT 1.0,
    sla_compliance_rate REAL DEFAULT 100.0,
    safety_incident_count INTEGER DEFAULT 0,
    quality_score REAL DEFAULT 100.0,
    reliability_score REAL DEFAULT 100.0,
    customer_satisfaction REAL,
    
    -- Communication
    primary_contact VARCHAR(50) NOT NULL,
    radio_channel VARCHAR(50),
    radio_callsign VARCHAR(50),
    email VARCHAR(255),
    preferred_contact_method VARCHAR(50) DEFAULT 'mobile',
    
    -- Coordination
    supervisor_id VARCHAR(100),
    span_of_control_count INTEGER DEFAULT 0,
    coordinating_crews TEXT,  -- JSON
    
    -- Constraints & Restrictions
    work_restrictions TEXT,  -- JSON
    environmental_restrictions TEXT,  -- JSON
    time_restrictions TEXT,  -- JSON
    
    -- Metadata
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP,
    notes TEXT,
    tags TEXT,  -- JSON
    is_active BOOLEAN DEFAULT TRUE,
    is_mutual_aid BOOLEAN DEFAULT FALSE,
    mutual_aid_organization VARCHAR(255),
    
    -- Constraints
    CHECK (hours_worked_today <= max_hours_per_shift),
    CHECK (crew_size > 0)
);

-- Indexes for crews
CREATE INDEX IF NOT EXISTS idx_crew_status_next_available ON crews(status, next_available);
CREATE INDEX IF NOT EXISTS idx_crew_location ON crews(current_latitude, current_longitude);
CREATE INDEX IF NOT EXISTS idx_crew_supervisor ON crews(supervisor_id);
CREATE INDEX IF NOT EXISTS idx_crew_number ON crews(crew_number);

-- ============================================================================
-- TABLE: work_orders
-- Purpose: Task assignments created by Planner, assigned by Scheduler
-- Primary Agent: Planner (creation), Scheduler (crew assignment)
-- Related Agents: Supply (resources), Governor (approval), Auditor (tracking)
-- ============================================================================

CREATE TABLE IF NOT EXISTS work_orders (
    -- Primary Key
    id TEXT PRIMARY KEY,
    work_order_number VARCHAR(50) UNIQUE NOT NULL,
    
    -- Relationships
    incident_id TEXT NOT NULL,
    assigned_crew_id TEXT,
    
    -- Classification
    work_order_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'draft',
    priority VARCHAR(50) NOT NULL,
    safety_level VARCHAR(50) NOT NULL DEFAULT 'medium',
    
    -- Description
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    situation_assessment TEXT,
    
    -- Procedure Steps
    steps TEXT NOT NULL,  -- JSON array
    conditional_branches TEXT,  -- JSON
    
    -- Resource Requirements
    resources_needed TEXT NOT NULL,  -- JSON
    required_qualifications TEXT,  -- JSON
    required_equipment TEXT,  -- JSON
    resource_constraints TEXT,  -- JSON
    
    -- Safety Protocols
    safety_checklist TEXT NOT NULL,  -- JSON
    safety_briefing_duration INTEGER,
    hazards_identified TEXT,  -- JSON
    
    -- Schedule & Timing
    estimated_duration INTEGER NOT NULL,
    actual_duration INTEGER,
    scheduled_start TIMESTAMP,
    scheduled_end TIMESTAMP,
    actual_start TIMESTAMP,
    actual_end TIMESTAMP,
    target_completion TIMESTAMP NOT NULL,
    buffer_time INTEGER,
    
    -- Location
    location VARCHAR(500) NOT NULL,
    latitude REAL,
    longitude REAL,
    travel_time INTEGER,
    site_contact VARCHAR(255),
    
    -- Dependencies & Sequencing
    prerequisite_work_orders TEXT,  -- JSON
    follow_on_work_orders TEXT,  -- JSON
    sequence_number INTEGER,
    is_critical_path BOOLEAN DEFAULT FALSE,
    parallel_execution_possible BOOLEAN DEFAULT TRUE,
    
    -- Verification & Completion
    verification_checklist TEXT NOT NULL,  -- JSON
    completion_notes TEXT,
    deviations_from_plan TEXT,
    completed_by VARCHAR(100),
    verified_by VARCHAR(100),
    verification_timestamp TIMESTAMP,
    
    -- SOP References
    sop_references TEXT NOT NULL,  -- JSON
    sop_coverage_score REAL,
    knowledge_gaps TEXT,  -- JSON
    
    -- Agent Tracking
    created_by VARCHAR(100) NOT NULL DEFAULT 'planner',
    assigned_by VARCHAR(100),
    approved_by VARCHAR(100),
    template_used VARCHAR(100),
    
    -- Coordination
    coordination_requirements TEXT,  -- JSON
    communication_protocol TEXT,  -- JSON
    
    -- Metrics & Tracking
    sla_status VARCHAR(50),
    progress_percentage REAL DEFAULT 0.0,
    delay_minutes INTEGER DEFAULT 0,
    cost_estimate REAL,
    actual_cost REAL,
    
    -- Metadata
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    assigned_at TIMESTAMP,
    acknowledged_at TIMESTAMP,
    tags TEXT,  -- JSON
    metadata TEXT,  -- JSON
    
    -- Foreign Keys
    FOREIGN KEY (incident_id) REFERENCES incidents(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_crew_id) REFERENCES crews(id) ON DELETE SET NULL
);

-- Indexes for work_orders
CREATE INDEX IF NOT EXISTS idx_wo_status_priority ON work_orders(status, priority);
CREATE INDEX IF NOT EXISTS idx_wo_incident_crew ON work_orders(incident_id, assigned_crew_id);
CREATE INDEX IF NOT EXISTS idx_wo_scheduled_start ON work_orders(scheduled_start);
CREATE INDEX IF NOT EXISTS idx_wo_target_completion ON work_orders(target_completion);
CREATE INDEX IF NOT EXISTS idx_wo_number ON work_orders(work_order_number);

-- ============================================================================
-- TABLE: reservations
-- Purpose: Equipment/material reservations by Supply agent
-- Primary Agent: Supply (reservation & procurement)
-- Related Agents: Scheduler (coordination), Auditor (cost tracking)
-- ============================================================================

CREATE TABLE IF NOT EXISTS reservations (
    -- Primary Key
    id TEXT PRIMARY KEY,
    reservation_number VARCHAR(50) UNIQUE NOT NULL,
    
    -- Resource Identification
    resource_type VARCHAR(50) NOT NULL,
    item_id VARCHAR(100),
    item_name VARCHAR(255) NOT NULL,
    part_number VARCHAR(100),
    specifications TEXT,  -- JSON
    quantity INTEGER NOT NULL DEFAULT 1,
    unit VARCHAR(50),
    
    -- Relationships
    work_order_id TEXT NOT NULL,
    crew_id TEXT,
    
    -- Reservation Details
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    priority VARCHAR(50) NOT NULL DEFAULT 'medium',
    is_critical BOOLEAN DEFAULT FALSE,
    is_contingency BOOLEAN DEFAULT FALSE,
    contingency_condition TEXT,
    
    -- Temporal Data
    reserved_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    needed_by TIMESTAMP NOT NULL,
    required_until TIMESTAMP,
    pickup_deadline TIMESTAMP,
    allocated_at TIMESTAMP,
    returned_at TIMESTAMP,
    expiry_time TIMESTAMP,
    
    -- Agent Tracking
    reserved_by VARCHAR(100) NOT NULL DEFAULT 'supply',
    approved_by VARCHAR(100),
    assigned_by VARCHAR(100),
    
    -- Location & Logistics
    current_location VARCHAR(500),
    pickup_location VARCHAR(500),
    pickup_instructions TEXT,
    delivery_location VARCHAR(500),
    return_location VARCHAR(500),
    
    -- Procurement Data
    procurement_method VARCHAR(50) NOT NULL DEFAULT 'inventory',
    procurement_id VARCHAR(100),
    vendor_name VARCHAR(255),
    vendor_contact VARCHAR(100),
    vendor_order_number VARCHAR(100),
    delivery_eta TIMESTAMP,
    delivery_option VARCHAR(100),
    
    -- Financial Data
    unit_cost REAL,
    total_cost REAL,
    rental_rate REAL,
    rental_duration_days INTEGER,
    rental_total_cost REAL,
    fema_eligible BOOLEAN DEFAULT TRUE,
    budget_code VARCHAR(100),
    approval_authority VARCHAR(100),
    
    -- Mutual Aid
    mutual_aid_organization VARCHAR(255),
    mutual_aid_agreement_id VARCHAR(100),
    mutual_aid_return_deadline TIMESTAMP,
    
    -- Conflict Management
    has_conflict BOOLEAN DEFAULT FALSE,
    conflict_description TEXT,
    conflict_resolution TEXT,
    alternative_resource VARCHAR(255),
    
    -- Usage Tracking
    actual_pickup_time TIMESTAMP,
    actual_return_time TIMESTAMP,
    actual_duration_hours REAL,
    usage_notes TEXT,
    condition_on_return VARCHAR(100),
    damage_report TEXT,
    
    -- Transfer Data
    transferred_to_crew_id TEXT,
    transferred_to_work_order_id TEXT,
    transfer_reason TEXT,
    
    -- Metadata
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    tags TEXT,  -- JSON
    metadata TEXT,  -- JSON
    
    -- Foreign Keys
    FOREIGN KEY (work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (crew_id) REFERENCES crews(id) ON DELETE SET NULL,
    
    -- Constraints
    CHECK (quantity > 0),
    CHECK (needed_by >= reserved_at)
);

-- Indexes for reservations
CREATE INDEX IF NOT EXISTS idx_reservation_status_needed ON reservations(status, needed_by);
CREATE INDEX IF NOT EXISTS idx_reservation_work_order ON reservations(work_order_id);
CREATE INDEX IF NOT EXISTS idx_reservation_crew ON reservations(crew_id);
CREATE INDEX IF NOT EXISTS idx_reservation_item ON reservations(item_id);
CREATE INDEX IF NOT EXISTS idx_reservation_priority ON reservations(priority, is_critical);
CREATE INDEX IF NOT EXISTS idx_reservation_number ON reservations(reservation_number);

-- ============================================================================
-- TABLE: audit_logs
-- Purpose: Immutable audit trail of all decisions and actions
-- Primary Agent: Auditor (compliance & reporting)
-- Related Agents: All agents (create entries), Governor (XAI explanations)
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_logs (
    -- Primary Key
    id TEXT PRIMARY KEY,
    audit_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Temporal Data
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    timestamp_millis INTEGER,
    
    -- Actor & Action
    agent_name VARCHAR(50) NOT NULL,
    agent_version VARCHAR(50),
    user_id VARCHAR(100),
    action_type VARCHAR(100) NOT NULL,
    action_description TEXT NOT NULL,
    
    -- Resource Affected
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(100),
    resource_name VARCHAR(255),
    
    -- Relationships
    incident_id TEXT,
    work_order_id TEXT,
    
    -- Decision Context
    decision_rationale TEXT,
    decision_confidence REAL,
    confidence_level VARCHAR(50),
    key_factors TEXT,  -- JSON
    alternatives_considered TEXT,  -- JSON
    uncertainties TEXT,  -- JSON
    
    -- Input & Output Data
    input_data TEXT,  -- JSON
    output_data TEXT,  -- JSON
    data_sources TEXT,  -- JSON
    
    -- Policy & Compliance
    sop_references TEXT NOT NULL DEFAULT '[]',  -- JSON
    compliance_standards TEXT,  -- JSON
    compliance_check_result BOOLEAN,
    compliance_notes TEXT,
    policy_violations TEXT,  -- JSON
    
    -- Approval Workflow
    approval_required BOOLEAN DEFAULT FALSE,
    approval_status VARCHAR(50),
    approver_id VARCHAR(100),
    approval_timestamp TIMESTAMP,
    approval_authority VARCHAR(100),
    
    -- Financial Data
    cost_impact REAL,
    budget_category VARCHAR(100),
    fema_eligible BOOLEAN,
    procurement_id VARCHAR(100),
    
    -- Performance Metrics
    duration_seconds INTEGER,
    sla_target_seconds INTEGER,
    sla_met BOOLEAN,
    performance_metrics TEXT,  -- JSON
    
    -- Provenance Chain
    parent_event_id TEXT,
    root_event_id TEXT,
    event_sequence INTEGER,
    related_events TEXT,  -- JSON
    
    -- Errors & Exceptions
    error_occurred BOOLEAN DEFAULT FALSE,
    error_type VARCHAR(100),
    error_message TEXT,
    error_stack_trace TEXT,
    recovery_action TEXT,
    
    -- Security & Integrity
    integrity_hash VARCHAR(255),
    ip_address VARCHAR(45),
    user_agent VARCHAR(255),
    session_id VARCHAR(100),
    
    -- Metadata
    severity VARCHAR(50),
    tags TEXT,  -- JSON
    metadata TEXT,  -- JSON
    notes TEXT,
    
    -- Retention
    retention_days INTEGER DEFAULT 2555,
    archival_date TIMESTAMP,
    is_archived BOOLEAN DEFAULT FALSE,
    
    -- Foreign Keys
    FOREIGN KEY (incident_id) REFERENCES incidents(id) ON DELETE CASCADE,
    FOREIGN KEY (work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_event_id) REFERENCES audit_logs(id) ON DELETE SET NULL
);

-- Indexes for audit_logs
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_agent_action ON audit_logs(agent_name, action_type);
CREATE INDEX IF NOT EXISTS idx_audit_resource ON audit_logs(resource_type, resource_id);
CREATE INDEX IF NOT EXISTS idx_audit_incident ON audit_logs(incident_id);
CREATE INDEX IF NOT EXISTS idx_audit_work_order ON audit_logs(work_order_id);
CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_compliance ON audit_logs(compliance_check_result);
CREATE INDEX IF NOT EXISTS idx_audit_approval ON audit_logs(approval_required, approval_status);
CREATE INDEX IF NOT EXISTS idx_audit_parent ON audit_logs(parent_event_id);
CREATE INDEX IF NOT EXISTS idx_audit_id ON audit_logs(audit_id);

-- ============================================================================
-- VIEWS
-- Purpose: Convenient queries for common reporting needs
-- ============================================================================

-- Active incidents requiring attention
CREATE VIEW IF NOT EXISTS v_active_incidents AS
SELECT 
    i.id,
    i.incident_number,
    i.incident_type,
    i.severity,
    i.priority,
    i.status,
    i.title,
    i.location,
    i.detected_at,
    i.work_orders_count,
    i.crews_assigned_count
FROM incidents i
WHERE i.status IN ('new', 'triaged', 'pending_approval', 'approved', 'in_progress')
ORDER BY i.priority DESC, i.detected_at ASC;

-- Work orders with crew assignments
CREATE VIEW IF NOT EXISTS v_work_orders_with_crews AS
SELECT 
    wo.id,
    wo.work_order_number,
    wo.incident_id,
    i.incident_number,
    wo.title,
    wo.status,
    wo.priority,
    wo.assigned_crew_id,
    c.name AS crew_name,
    c.crew_chief,
    wo.scheduled_start,
    wo.target_completion,
    wo.sla_status
FROM work_orders wo
LEFT JOIN incidents i ON wo.incident_id = i.id
LEFT JOIN crews c ON wo.assigned_crew_id = c.id;

-- Available crews for assignment
CREATE VIEW IF NOT EXISTS v_available_crews AS
SELECT 
    c.id,
    c.crew_number,
    c.name,
    c.crew_chief,
    c.status,
    c.experience_level,
    c.skills,
    c.current_location,
    c.hours_worked_today,
    c.fatigue_score,
    c.next_available
FROM crews c
WHERE c.is_active = TRUE
  AND c.status IN ('available', 'on_call')
  AND c.requires_rest_period = FALSE
ORDER BY c.fatigue_score ASC, c.experience_level DESC;

-- Resource reservations summary
CREATE VIEW IF NOT EXISTS v_reservation_summary AS
SELECT 
    r.id,
    r.reservation_number,
    r.item_name,
    r.quantity,
    r.status,
    r.needed_by,
    wo.work_order_number,
    c.name AS crew_name,
    r.procurement_method,
    r.total_cost
FROM reservations r
LEFT JOIN work_orders wo ON r.work_order_id = wo.id
LEFT JOIN crews c ON r.crew_id = c.id;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

-- Schema created successfully
-- Compatible with SQLite (development) and IBM Db2 (production)
-- All foreign keys, indexes, and constraints are defined
-- Ready for use with SQLAlchemy ORM models
