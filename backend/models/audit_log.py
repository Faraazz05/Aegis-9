# models/audit_log.py
"""
AEGIS-9 Audit Log Model

Immutable record of all decisions, actions, and agent interactions.
The Auditor agent uses this model to maintain comprehensive, tamper-evident
audit trails for regulatory compliance (FEMA, OSHA, EPA), performance analysis,
and lessons learned documentation.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime, 
    Boolean, JSON, Enum as SQLEnum, ForeignKey, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import db
import enum


# ==================== ENUMS ====================

class AgentType(str, enum.Enum):
    """
    AEGIS-9 agent types that can create audit entries.
    Reference: All 7 agents in the system
    """
    ORCHESTRATOR = "orchestrator"    # Central coordinator
    SENTINEL = "sentinel"            # Incident detection & triage
    GOVERNOR = "governor"            # XAI & approval gate
    PLANNER = "planner"              # Work order documentation
    SCHEDULER = "scheduler"          # Resource coordination
    SUPPLY = "supply"                # Inventory & procurement
    AUDITOR = "auditor"              # Compliance & audit trail
    SYSTEM = "system"                # System-level events
    HUMAN = "human"                  # Human user actions


class ActionType(str, enum.Enum):
    """
    Types of actions that trigger audit log entries.
    Reference: Auditor Agent Section 3.1 Event Logging Protocol
    """
    # Incident lifecycle
    INCIDENT_DETECTED = "incident_detected"
    INCIDENT_TRIAGED = "incident_triaged"
    INCIDENT_ESCALATED = "incident_escalated"
    INCIDENT_RESOLVED = "incident_resolved"
    INCIDENT_CLOSED = "incident_closed"
    
    # Approval workflow
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_DENIED = "approval_denied"
    APPROVAL_ESCALATED = "approval_escalated"
    
    # Work order management
    WORK_ORDER_CREATED = "work_order_created"
    WORK_ORDER_ASSIGNED = "work_order_assigned"
    WORK_ORDER_STARTED = "work_order_started"
    WORK_ORDER_COMPLETED = "work_order_completed"
    WORK_ORDER_VERIFIED = "work_order_verified"
    WORK_ORDER_CANCELLED = "work_order_cancelled"
    
    # Crew management
    CREW_ASSIGNED = "crew_assigned"
    CREW_DISPATCHED = "crew_dispatched"
    CREW_ARRIVED = "crew_arrived"
    CREW_COMPLETED = "crew_completed"
    
    # Resource management
    RESOURCE_RESERVED = "resource_reserved"
    RESOURCE_ALLOCATED = "resource_allocated"
    RESOURCE_RETURNED = "resource_returned"
    PROCUREMENT_INITIATED = "procurement_initiated"
    PROCUREMENT_APPROVED = "procurement_approved"
    PROCUREMENT_COMPLETED = "procurement_completed"
    
    # Policy & compliance
    POLICY_CHECKED = "policy_checked"
    POLICY_VIOLATED = "policy_violated"
    COMPLIANCE_VERIFIED = "compliance_verified"
    COMPLIANCE_EXCEPTION = "compliance_exception"
    
    # Decision making
    DECISION_MADE = "decision_made"
    OPTION_EVALUATED = "option_evaluated"
    RECOMMENDATION_GENERATED = "recommendation_generated"
    
    # System events
    SYSTEM_ERROR = "system_error"
    DATA_UPDATED = "data_updated"
    STATUS_CHANGED = "status_changed"
    NOTIFICATION_SENT = "notification_sent"
    
    # Audit & reporting
    REPORT_GENERATED = "report_generated"
    AUDIT_EXPORTED = "audit_exported"
    LESSON_LEARNED = "lesson_learned"


class ResourceType(str, enum.Enum):
    """Types of resources that can be affected by actions."""
    INCIDENT = "incident"
    WORK_ORDER = "work_order"
    CREW = "crew"
    EQUIPMENT = "equipment"
    MATERIAL = "material"
    RESERVATION = "reservation"
    PROCUREMENT = "procurement"
    POLICY = "policy"
    USER = "user"
    SYSTEM = "system"


class ComplianceStandard(str, enum.Enum):
    """
    Compliance standards tracked by Auditor.
    Reference: Auditor Agent Section 3.3 Compliance Monitoring
    """
    FEMA = "fema"                    # FEMA PDAT procurement requirements
    OSHA = "osha"                    # OSHA safety protocols
    EPA = "epa"                      # EPA environmental regulations
    NERC = "nerc"                    # NERC critical infrastructure protection
    NIST_CSF = "nist_csf"            # NIST Cybersecurity Framework
    ISO_22301 = "iso_22301"          # ISO 22301 Business Continuity
    ISO_9001 = "iso_9001"            # ISO 9001 Quality Management
    ISO_45001 = "iso_45001"          # ISO 45001 Occupational Health & Safety
    NIMS_ICS = "nims_ics"            # NIMS Incident Command System
    APPA = "appa"                    # APPA Public Power Best Practices
    MA_101 = "ma_101"                # EEI MA-101 Restoration Process


class ConfidenceLevel(str, enum.Enum):
    """
    Decision confidence levels for XAI explainability.
    Reference: Governor Agent XAI confidence calibration
    """
    HIGH = "high"        # >85% - Complete data, exact policy match, precedent cases
    MEDIUM = "medium"    # 60-85% - Analogous policy, minor data gaps, first-time scenario
    LOW = "low"          # <60% - Significant gaps, novel scenario, expert review recommended


# ==================== AUDIT LOG MODEL ====================

class AuditLog(db.Model):
    """
    Immutable audit trail entry for all AEGIS-9 decisions and actions.
    
    The Auditor agent maintains comprehensive, tamper-evident logs following
    FEMA PDAT audit requirements, NIST CSF compliance monitoring, and ISO 22301
    business continuity governance standards. All entries are append-only with
    cryptographic integrity verification.
    """
    
    __tablename__ = 'audit_logs'
    
    # ==================== PRIMARY FIELDS ====================
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique audit log entry identifier (UUID)"
    )
    
    audit_id = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable audit ID (AUD-YYYY-MMDD-HHmmss-nnn)"
    )
    
    # ==================== TEMPORAL DATA ====================
    
    timestamp = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="UTC timestamp with millisecond precision"
    )
    
    timestamp_millis = Column(
        Integer,
        nullable=True,
        comment="Milliseconds component for sub-second precision"
    )
    
    # ==================== ACTOR & ACTION ====================
    
    agent_name = Column(
        SQLEnum(AgentType),
        nullable=False,
        index=True,
        comment="Agent or user who took the action"
    )
    
    agent_version = Column(
        String(50),
        nullable=True,
        comment="Agent software version (for forensic analysis)"
    )
    
    user_id = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Human user ID if action taken by user"
    )
    
    action_type = Column(
        SQLEnum(ActionType),
        nullable=False,
        index=True,
        comment="Type of action performed"
    )
    
    action_description = Column(
        Text,
        nullable=False,
        comment="Clear narrative description of action"
    )
    
    # ==================== RESOURCE AFFECTED ====================
    
    resource_type = Column(
        SQLEnum(ResourceType),
        nullable=False,
        index=True,
        comment="Type of resource affected by action"
    )
    
    resource_id = Column(
        String(100),
        nullable=True,
        index=True,
        comment="ID of affected resource (incident_id, work_order_id, etc.)"
    )
    
    resource_name = Column(
        String(255),
        nullable=True,
        comment="Human-readable resource name"
    )
    
    # ==================== RELATIONSHIPS ====================
    
    incident_id = Column(
        UUID(as_uuid=True),
        ForeignKey('incidents.id', ondelete='CASCADE'),
        nullable=True,
        index=True,
        comment="Related incident (if applicable)"
    )
    
    incident = relationship(
        'Incident',
        back_populates='audit_logs'
    )
    
    work_order_id = Column(
        UUID(as_uuid=True),
        ForeignKey('work_orders.id', ondelete='CASCADE'),
        nullable=True,
        index=True,
        comment="Related work order (if applicable)"
    )
    
    work_order = relationship(
        'WorkOrder',
        back_populates='audit_logs'
    )
    
    # ==================== DECISION CONTEXT ====================
    
    decision_rationale = Column(
        Text,
        nullable=True,
        comment="XAI explanation for decision (Governor XAI cards)"
    )
    
    decision_confidence = Column(
        Float,
        nullable=True,
        comment="Decision confidence score (0-1 or 0-100)"
    )
    
    confidence_level = Column(
        SQLEnum(ConfidenceLevel),
        nullable=True,
        comment="Confidence level classification (HIGH/MEDIUM/LOW)"
    )
    
    key_factors = Column(
        JSON,
        nullable=True,
        comment="Key factors that influenced decision with weights"
    )
    # Format: [
    #   {"factor": "Travel Time", "weight": 40, "value": "15 min"},
    #   {"factor": "Crew Experience", "weight": 30, "value": "Senior"},
    #   {"factor": "Workload", "weight": 20, "value": "3.5 hrs today"}
    # ]
    
    alternatives_considered = Column(
        JSON,
        nullable=True,
        comment="Alternative options evaluated (Governor trade-offs)"
    )
    # Format: [
    #   {
    #     "option": "Crew A",
    #     "pros": ["Closest", "Available now"],
    #     "cons": ["Less experienced"],
    #     "selected": false
    #   },
    #   {
    #     "option": "Crew B",
    #     "pros": ["Most experienced", "Better equipment"],
    #     "cons": ["15 min farther"],
    #     "selected": true
    #   }
    # ]
    
    uncertainties = Column(
        JSON,
        nullable=True,
        comment="Identified uncertainties and assumptions"
    )
    # Format: {
    #   "uncertainties": [
    #     "Weather forecast accuracy ±5°F",
    #     "Traffic conditions may change"
    #   ],
    #   "assumptions": [
    #     "Equipment functional (last inspected 2 days ago)",
    #     "No additional incidents during execution"
    #   ]
    # }
    
    # ==================== INPUT & OUTPUT DATA ====================
    
    input_data = Column(
        JSON,
        nullable=True,
        comment="Input data used to make decision (complete context)"
    )
    
    output_data = Column(
        JSON,
        nullable=True,
        comment="Output/result of action"
    )
    
    data_sources = Column(
        JSON,
        nullable=True,
        comment="Sources of input data (provenance chain)"
    )
    # Format: [
    #   {"source": "sensor_network", "id": "TEMP-047", "value": "95°C"},
    #   {"source": "inventory_db", "query": "thermal_camera", "result": "available"}
    # ]
    
    # ==================== POLICY & COMPLIANCE ====================
    
    sop_references = Column(
        JSON,
        nullable=False,
        default=list,
        comment="SOPs and policies cited in decision"
    )
    # Format: [
    #   {
    #     "document": "MA-101",
    #     "section": "3.4",
    #     "title": "Equipment Isolation Procedures",
    #     "compliance": "required"
    #   },
    #   {
    #     "document": "OSHA 1910.147",
    #     "section": "c(4)",
    #     "title": "Lockout/Tagout Procedures",
    #     "compliance": "required"
    #   }
    # ]
    
    compliance_standards = Column(
        JSON,
        nullable=True,
        comment="Compliance standards applicable to action"
    )
    # Format: ["FEMA", "OSHA", "ISO_22301"]
    
    compliance_check_result = Column(
        Boolean,
        nullable=True,
        comment="Whether action passed compliance verification"
    )
    
    compliance_notes = Column(
        Text,
        nullable=True,
        comment="Additional compliance verification notes"
    )
    
    policy_violations = Column(
        JSON,
        nullable=True,
        comment="Any policy violations detected"
    )
    # Format: [
    #   {
    #     "policy": "G-102",
    #     "section": "3.1",
    #     "violation": "Threshold exceeded (1200 > 500)",
    #     "severity": "high",
    #     "action_taken": "Escalated to VP for approval"
    #   }
    # ]
    
    # ==================== APPROVAL WORKFLOW ====================
    
    approval_required = Column(
        Boolean,
        default=False,
        comment="Whether action required approval"
    )
    
    approval_status = Column(
        String(50),
        nullable=True,
        comment="Approval status (pending, approved, denied, auto-approved)"
    )
    
    approver_id = Column(
        String(100),
        nullable=True,
        comment="ID of approver (if human approval)"
    )
    
    approval_timestamp = Column(
        DateTime,
        nullable=True,
        comment="When approval was granted/denied"
    )
    
    approval_authority = Column(
        String(100),
        nullable=True,
        comment="Authority level that approved (auto, supervisor, executive)"
    )
    
    # ==================== FINANCIAL DATA ====================
    
    cost_impact = Column(
        Float,
        nullable=True,
        comment="Financial cost of action (for FEMA reimbursement)"
    )
    
    budget_category = Column(
        String(100),
        nullable=True,
        comment="Budget category charged"
    )
    
    fema_eligible = Column(
        Boolean,
        nullable=True,
        comment="Whether expense qualifies for FEMA reimbursement"
    )
    
    procurement_id = Column(
        String(100),
        nullable=True,
        comment="Reference to procurement record (if applicable)"
    )
    
    # ==================== PERFORMANCE METRICS ====================
    
    duration_seconds = Column(
        Integer,
        nullable=True,
        comment="Duration of action in seconds"
    )
    
    sla_target_seconds = Column(
        Integer,
        nullable=True,
        comment="SLA target duration in seconds"
    )
    
    sla_met = Column(
        Boolean,
        nullable=True,
        comment="Whether SLA was met"
    )
    
    performance_metrics = Column(
        JSON,
        nullable=True,
        comment="Additional performance metrics"
    )
    # Format: {
    #   "response_time": 127,
    #   "accuracy": 0.95,
    #   "resource_efficiency": 0.88
    # }
    
    # ==================== PROVENANCE CHAIN ====================
    
    parent_event_id = Column(
        UUID(as_uuid=True),
        ForeignKey('audit_logs.id', ondelete='SET NULL'),
        nullable=True,
        comment="Parent event that caused this action (provenance)"
    )
    
    root_event_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="Root event at start of provenance chain"
    )
    
    event_sequence = Column(
        Integer,
        nullable=True,
        comment="Sequence number in event chain (1, 2, 3...)"
    )
    
    related_events = Column(
        JSON,
        nullable=True,
        comment="IDs of related events (siblings, dependencies)"
    )
    
    # ==================== ERRORS & EXCEPTIONS ====================
    
    error_occurred = Column(
        Boolean,
        default=False,
        comment="Whether an error occurred during action"
    )
    
    error_type = Column(
        String(100),
        nullable=True,
        comment="Error type/classification"
    )
    
    error_message = Column(
        Text,
        nullable=True,
        comment="Error message details"
    )
    
    error_stack_trace = Column(
        Text,
        nullable=True,
        comment="Stack trace (for debugging)"
    )
    
    recovery_action = Column(
        Text,
        nullable=True,
        comment="Action taken to recover from error"
    )
    
    # ==================== SECURITY & INTEGRITY ====================
    
    integrity_hash = Column(
        String(255),
        nullable=True,
        comment="Cryptographic hash for tamper detection"
    )
    
    ip_address = Column(
        String(45),
        nullable=True,
        comment="IP address of actor (for security audit)"
    )
    
    user_agent = Column(
        String(255),
        nullable=True,
        comment="User agent string (if web request)"
    )
    
    session_id = Column(
        String(100),
        nullable=True,
        comment="Session ID (for session tracking)"
    )
    
    # ==================== METADATA ====================
    
    severity = Column(
        String(50),
        nullable=True,
        comment="Event severity (critical, high, medium, low)"
    )
    
    tags = Column(
        JSON,
        nullable=True,
        comment="Tags for categorization and search"
    )
    
    audit_metadata = Column(
        JSON,
        nullable=True,
        comment="Additional flexible metadata"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional notes or observations"
    )
    
    # ==================== RETENTION ====================
    
    retention_days = Column(
        Integer,
        default=2555,  # 7 years
        comment="Days to retain this audit entry"
    )
    
    archival_date = Column(
        DateTime,
        nullable=True,
        comment="Date when entry should be archived"
    )
    
    is_archived = Column(
        Boolean,
        default=False,
        comment="Whether entry has been archived"
    )
    
    # ==================== INDEXES ====================
    
    __table_args__ = (
        Index('idx_audit_timestamp', 'timestamp'),
        Index('idx_audit_agent_action', 'agent_name', 'action_type'),
        Index('idx_audit_resource', 'resource_type', 'resource_id'),
        Index('idx_audit_incident', 'incident_id'),
        Index('idx_audit_work_order', 'work_order_id'),
        Index('idx_audit_user', 'user_id'),
        Index('idx_audit_compliance', 'compliance_check_result'),
        Index('idx_audit_approval', 'approval_required', 'approval_status'),
        Index('idx_audit_parent', 'parent_event_id'),
        {'comment': 'Immutable audit trail maintained by Auditor agent'}
    )
    
    # ==================== METHODS ====================
    
    def __init__(self, **kwargs):
        """Initialize audit log entry with auto-generated audit ID."""
        super().__init__(**kwargs)
        if not self.audit_id:
            self.audit_id = self.generate_audit_id()
        
        # Calculate archival date based on retention policy
        if not self.archival_date and self.retention_days:
            from datetime import timedelta
            self.archival_date = datetime.utcnow() + timedelta(days=self.retention_days)
    
    @staticmethod
    def generate_audit_id() -> str:
        """
        Generate human-readable audit ID.
        Format: AUD-YYYY-MMDD-HHmmss-nnn
        
        Returns:
            str: Formatted audit ID
        """
        now = datetime.utcnow()
        timestamp_str = now.strftime('%Y-%m%d-%H%M%S')
        
        # Count entries in same second
        second_start = datetime(now.year, now.month, now.day, now.hour, now.minute, now.second)
        second_end = second_start + timedelta(seconds=1)
        count = AuditLog.query.filter(
            AuditLog.timestamp >= second_start,
            AuditLog.timestamp < second_end
        ).count()
        
        return f"AUD-{timestamp_str}-{count + 1:03d}"
    
    def calculate_integrity_hash(self) -> str:
        """
        Calculate cryptographic hash for tamper detection.
        
        Uses SHA-256 hash of critical fields for integrity verification.
        
        Returns:
            str: Hex-encoded SHA-256 hash
        """
        import hashlib
        import json
        
        # Combine critical fields
        hash_input = {
            'audit_id': self.audit_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'agent_name': self.agent_name.value if self.agent_name else None,
            'action_type': self.action_type.value if self.action_type else None,
            'resource_id': self.resource_id,
            'decision_rationale': self.decision_rationale,
            'parent_event_id': str(self.parent_event_id) if self.parent_event_id else None
        }
        
        hash_string = json.dumps(hash_input, sort_keys=True)
        hash_bytes = hash_string.encode('utf-8')
        return hashlib.sha256(hash_bytes).hexdigest()
    
    def verify_integrity(self) -> bool:
        """
        Verify audit entry integrity.
        
        Returns:
            bool: True if integrity hash matches, False if tampered
        """
        if not self.integrity_hash:
            return True  # No hash to verify
        
        calculated_hash = self.calculate_integrity_hash()
        return calculated_hash == self.integrity_hash
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """
        Convert audit log to dictionary for JSON serialization.
        
        Args:
            include_sensitive: Whether to include sensitive fields (IP, stack trace)
            
        Returns:
            dict: Audit log data
        """
        data = {
            'id': str(self.id),
            'audit_id': self.audit_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'agent_name': self.agent_name.value if self.agent_name else None,
            'user_id': self.user_id,
            'action_type': self.action_type.value if self.action_type else None,
            'action_description': self.action_description,
            'resource_type': self.resource_type.value if self.resource_type else None,
            'resource_id': self.resource_id,
            'resource_name': self.resource_name,
            'incident_id': str(self.incident_id) if self.incident_id else None,
            'work_order_id': str(self.work_order_id) if self.work_order_id else None,
            'decision_rationale': self.decision_rationale,
            'decision_confidence': self.decision_confidence,
            'confidence_level': self.confidence_level.value if self.confidence_level else None,
            'key_factors': self.key_factors,
            'alternatives_considered': self.alternatives_considered,
            'sop_references': self.sop_references,
            'compliance_check_result': self.compliance_check_result,
            'approval_status': self.approval_status,
            'cost_impact': self.cost_impact,
            'sla_met': self.sla_met,
            'tags': self.tags,
        }
        
        if include_sensitive:
            data.update({
                'ip_address': self.ip_address,
                'error_stack_trace': self.error_stack_trace,
                'integrity_hash': self.integrity_hash,
            })
        
        return data
    
    def __repr__(self) -> str:
        """String representation of audit log."""
        return (
            f"<AuditLog {self.audit_id} "
            f"agent={self.agent_name.value if self.agent_name else 'N/A'} "
            f"action={self.action_type.value if self.action_type else 'N/A'} "
            f"timestamp={self.timestamp}>"
        )


# Export model and enums
__all__ = [
    'AuditLog',
    'AgentType',
    'ActionType',
    'ResourceType',
    'ComplianceStandard',
    'ConfidenceLevel'
]
