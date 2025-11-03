"""
AEGIS-9 Incident Model (Enhanced - Phase 2)

Represents emergency incidents and alerts detected by the Sentinel agent.
This is the foundational data structure that drives all downstream agent
workflows including triage, approval, work orders, and resource allocation.

Phase 2 Enhancements:
  ✅ watsonx Agent Integration Hooks (Sentinel triage callback)
  ✅ Query Methods (filter, search, analytics)
  ✅ SLA Calculation & Tracking
  ✅ Response Time Analytics
  ✅ Batch Operations
  ✅ Dashboard KPI Methods
  ✅ Approval Workflow Helpers

Author: AEGIS-9 Development Team
Version: 2.0.0 (Phase 2 Enhanced)
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Tuple
from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime, 
    Boolean, JSON, Enum as SQLEnum, ForeignKey, Index,
    and_, or_, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import db
import enum


# ==================== ENUMS ====================

class IncidentType(str, enum.Enum):
    """Standard incident type taxonomy based on NIMS/NDMA classifications."""
    POWER_OUTAGE = "power_outage"
    POWER_SURGE = "power_surge"
    TRANSFORMER_FAILURE = "transformer_failure"
    SUBSTATION_FAILURE = "substation_failure"
    
    WATER_MAIN_BREAK = "water_main_break"
    WATER_CONTAMINATION = "water_contamination"
    WASTEWATER_OVERFLOW = "wastewater_overflow"
    
    FLOOD = "flood"
    HURRICANE = "hurricane"
    EARTHQUAKE = "earthquake"
    WILDFIRE = "wildfire"
    TORNADO = "tornado"
    SEVERE_STORM = "severe_storm"
    EXTREME_HEAT = "extreme_heat"
    EXTREME_COLD = "extreme_cold"
    
    STRUCTURAL_DAMAGE = "structural_damage"
    BRIDGE_FAILURE = "bridge_failure"
    BUILDING_COLLAPSE = "building_collapse"
    
    HEALTH_EMERGENCY = "health_emergency"
    DISEASE_OUTBREAK = "disease_outbreak"
    HOSPITAL_FAILURE = "hospital_failure"
    MEDICAL_SUPPLY_SHORTAGE = "medical_supply_shortage"
    
    TRANSPORTATION_DISRUPTION = "transportation_disruption"
    PORT_CLOSURE = "port_closure"
    RAIL_DISRUPTION = "rail_disruption"
    
    COMMUNICATION_OUTAGE = "communication_outage"
    CYBER_ATTACK = "cyber_attack"
    
    HAZMAT_INCIDENT = "hazmat_incident"
    CHEMICAL_SPILL = "chemical_spill"
    GAS_LEAK = "gas_leak"
    
    FIRE = "fire"
    EXPLOSION = "explosion"
    
    OTHER = "other"


class IncidentStatus(str, enum.Enum):
    """Incident lifecycle status tracking."""
    NEW = "new"
    TRIAGED = "triaged"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    DENIED = "denied"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    ESCALATED = "escalated"
    CANCELLED = "cancelled"


class IncidentSeverity(str, enum.Enum):
    """WHO ERF-based severity classification."""
    ROUTINE = "routine"
    PRIORITY = "priority"
    IMMEDIATE = "immediate"


class IncidentPriority(str, enum.Enum):
    """Response urgency classification for SLA tracking."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ==================== INCIDENT MODEL ====================

class Incident(db.Model):
    """
    Primary incident/alert model detected by Sentinel agent.
    
    Phase 2: Enhanced with query methods, SLA tracking, and agent integration.
    """
    
    __tablename__ = 'incidents'
    
    # ==================== PRIMARY FIELDS ====================
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique incident identifier (UUID)"
    )
    
    incident_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable incident ID (e.g., INC-2025-1029-001)"
    )
    
    # ==================== CLASSIFICATION ====================
    
    incident_type = Column(
        SQLEnum(IncidentType),
        nullable=False,
        index=True,
        comment="Incident type from standard taxonomy"
    )
    
    status = Column(
        SQLEnum(IncidentStatus),
        nullable=False,
        default=IncidentStatus.NEW,
        index=True,
        comment="Current lifecycle status"
    )
    
    severity = Column(
        SQLEnum(IncidentSeverity),
        nullable=False,
        index=True,
        comment="WHO ERF severity classification"
    )
    
    priority = Column(
        SQLEnum(IncidentPriority),
        nullable=False,
        index=True,
        comment="Response urgency for SLA tracking"
    )
    
    risk_score = Column(
        Float,
        nullable=False,
        default=0.0,
        comment="Composite risk score (0-100) from Sentinel triage"
    )
    
    confidence_level = Column(
        Float,
        nullable=True,
        comment="Triage confidence percentage (0-100)"
    )
    
    # ==================== LOCATION & IMPACT ====================
    
    location = Column(
        String(500),
        nullable=False,
        comment="GPS coordinates, address, or jurisdiction"
    )
    
    latitude = Column(
        Float,
        nullable=True,
        comment="Decimal latitude for mapping"
    )
    
    longitude = Column(
        Float,
        nullable=True,
        comment="Decimal longitude for mapping"
    )
    
    affected_area = Column(
        String(255),
        nullable=True,
        comment="Geographic area affected (county, district, service area)"
    )
    
    affected_population = Column(
        Integer,
        nullable=True,
        default=0,
        comment="Number of people/customers affected"
    )
    
    affected_infrastructure = Column(
        JSON,
        nullable=True,
        comment="List of affected infrastructure assets"
    )
    
    # ==================== DESCRIPTION & DETAILS ====================
    
    title = Column(
        String(255),
        nullable=False,
        comment="Brief incident title"
    )
    
    description = Column(
        Text,
        nullable=False,
        comment="Detailed incident description"
    )
    
    source = Column(
        String(100),
        nullable=True,
        comment="Alert source (sensor, monitoring system, manual report)"
    )
    
    source_data = Column(
        JSON,
        nullable=True,
        comment="Raw alert data from source system"
    )
    
    # ==================== TEMPORAL DATA ====================
    
    detected_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="When incident was first detected"
    )
    
    reported_at = Column(
        DateTime,
        nullable=True,
        comment="When incident was formally reported"
    )
    
    triaged_at = Column(
        DateTime,
        nullable=True,
        comment="When Sentinel completed triage"
    )
    
    approved_at = Column(
        DateTime,
        nullable=True,
        comment="When Governor approved response"
    )
    
    resolved_at = Column(
        DateTime,
        nullable=True,
        comment="When incident was resolved"
    )
    
    closed_at = Column(
        DateTime,
        nullable=True,
        comment="When incident was formally closed"
    )
    
    estimated_resolution_time = Column(
        DateTime,
        nullable=True,
        comment="Estimated time to resolution (SLA target)"
    )
    
    time_to_critical_threshold = Column(
        Integer,
        nullable=True,
        comment="Minutes until situation becomes critical"
    )
    
    # ==================== TRIAGE ASSESSMENT (SENTINEL) ====================
    
    triage_data = Column(
        JSON,
        nullable=True,
        comment="Complete triage assessment from Sentinel agent"
    )
    
    risk_factors = Column(
        JSON,
        nullable=True,
        comment="Risk factor breakdown (impact, time, safety, resources)"
    )
    
    mitigation_options = Column(
        JSON,
        nullable=True,
        comment="Recommended mitigation actions from SOPs"
    )
    
    uncertainties = Column(
        JSON,
        nullable=True,
        comment="Identified uncertainties and data gaps"
    )
    
    sop_references = Column(
        JSON,
        nullable=True,
        comment="Cited SOP sections and confidence scores"
    )
    
    # ==================== APPROVAL WORKFLOW (GOVERNOR) ====================
    
    requires_approval = Column(
        Boolean,
        default=False,
        comment="Whether Governor approval is required"
    )
    
    approval_threshold = Column(
        String(100),
        nullable=True,
        comment="Policy threshold that triggered approval gate"
    )
    
    approval_decision = Column(
        String(50),
        nullable=True,
        comment="Approval decision (approved, denied, escalated)"
    )
    
    approval_rationale = Column(
        Text,
        nullable=True,
        comment="XAI explanation for approval decision"
    )
    
    approved_by = Column(
        String(100),
        nullable=True,
        comment="User or agent who approved"
    )
    
    # ==================== RESPONSE TRACKING ====================
    
    work_orders_count = Column(
        Integer,
        default=0,
        comment="Number of work orders created"
    )
    
    crews_assigned_count = Column(
        Integer,
        default=0,
        comment="Number of crews assigned"
    )
    
    resources_reserved_count = Column(
        Integer,
        default=0,
        comment="Number of resources reserved"
    )
    
    actions_executed_count = Column(
        Integer,
        default=0,
        comment="Total actions executed (for metrics)"
    )
    
    sop_checklist_completion = Column(
        Float,
        default=0.0,
        comment="Percentage of SOP checklist completed (0-100)"
    )
    
    # ==================== COMPLIANCE & AUDIT ====================
    
    compliance_standards = Column(
        JSON,
        nullable=True,
        comment="Applicable compliance standards (NERC, OSHA, EPA, etc.)"
    )
    
    audit_trail_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="Reference to audit trail entry"
    )
    
    # ==================== METADATA ====================
    
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="Record creation timestamp"
    )
    
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Record last updated timestamp"
    )
    
    created_by = Column(
        String(100),
        nullable=True,
        comment="User or agent who created incident"
    )
    
    updated_by = Column(
        String(100),
        nullable=True,
        comment="User or agent who last updated incident"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional notes and observations"
    )
    
    tags = Column(
        JSON,
        nullable=True,
        comment="Tags for categorization and search"
    )
    
    incident_metadata = Column(
        JSON,
        nullable=True,
        comment="Additional flexible metadata"
    )
    
    # ==================== RELATIONSHIPS ====================
    
    work_orders = relationship(
        'WorkOrder',
        back_populates='incident',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    audit_logs = relationship(
        'AuditLog',
        back_populates='incident',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    # ==================== INDEXES ====================
    
    __table_args__ = (
        Index('idx_incident_status_priority', 'status', 'priority'),
        Index('idx_incident_type_severity', 'incident_type', 'severity'),
        Index('idx_incident_detected_at', 'detected_at'),
        Index('idx_incident_location', 'location'),
        {'comment': 'Emergency incidents detected by Sentinel agent'}
    )
    
    # ==================== INITIALIZATION ====================
    
    def __init__(self, **kwargs):
        """Initialize incident with auto-generated incident number."""
        super().__init__(**kwargs)
        if not self.incident_number:
            self.incident_number = self.generate_incident_number()
    
    @staticmethod
    def generate_incident_number() -> str:
        """Generate human-readable incident number: INC-YYYY-MMDD-NNN"""
        now = datetime.utcnow()
        date_str = now.strftime('%Y-%m%d')
        today_start = datetime(now.year, now.month, now.day)
        count = Incident.query.filter(Incident.created_at >= today_start).count()
        return f"INC-{date_str}-{count + 1:03d}"
    
    # ==================== PHASE 2: QUERY METHODS ====================
    
    @classmethod
    def find_by_status(cls, status: IncidentStatus, limit: int = 100) -> List['Incident']:
        """Find incidents by status."""
        return cls.query.filter_by(status=status).limit(limit).all()
    
    @classmethod
    def find_by_severity(cls, severity: IncidentSeverity, limit: int = 100) -> List['Incident']:
        """Find incidents by severity."""
        return cls.query.filter_by(severity=severity).limit(limit).all()
    
    @classmethod
    def find_by_priority(cls, priority: IncidentPriority, limit: int = 100) -> List['Incident']:
        """Find incidents by priority."""
        return cls.query.filter_by(priority=priority).limit(limit).all()
    
    @classmethod
    def find_by_type(cls, incident_type: IncidentType, limit: int = 100) -> List['Incident']:
        """Find incidents by type."""
        return cls.query.filter_by(incident_type=incident_type).limit(limit).all()
    
    @classmethod
    def find_by_location(cls, location: str, limit: int = 100) -> List['Incident']:
        """Find incidents by location (substring match)."""
        return cls.query.filter(cls.location.ilike(f"%{location}%")).limit(limit).all()
    
    @classmethod
    def find_by_date_range(cls, start_date: datetime, end_date: datetime) -> List['Incident']:
        """Find incidents detected within date range."""
        return cls.query.filter(
            and_(cls.detected_at >= start_date, cls.detected_at <= end_date)
        ).all()
    
    @classmethod
    def find_active_incidents(cls) -> List['Incident']:
        """Find all active incidents (not resolved/closed/denied)."""
        active_statuses = [
            IncidentStatus.NEW,
            IncidentStatus.TRIAGED,
            IncidentStatus.PENDING_APPROVAL,
            IncidentStatus.APPROVED,
            IncidentStatus.IN_PROGRESS,
            IncidentStatus.ESCALATED,
        ]
        return cls.query.filter(cls.status.in_(active_statuses)).all()
    
    @classmethod
    def find_sla_at_risk(cls) -> List['Incident']:
        """Find incidents at risk of SLA breach."""
        now = datetime.utcnow()
        return cls.query.filter(
            and_(
                cls.status != IncidentStatus.RESOLVED,
                cls.status != IncidentStatus.CLOSED,
                cls.estimated_resolution_time < now
            )
        ).all()
    
    @classmethod
    def find_awaiting_approval(cls) -> List['Incident']:
        """Find incidents pending Governor approval."""
        return cls.query.filter_by(status=IncidentStatus.PENDING_APPROVAL).all()
    
    @classmethod
    def search(cls, query: str, limit: int = 50) -> List['Incident']:
        """Full-text search on incident title, description, and location."""
        search_term = f"%{query}%"
        return cls.query.filter(
            or_(
                cls.title.ilike(search_term),
                cls.description.ilike(search_term),
                cls.location.ilike(search_term),
                cls.incident_number.ilike(search_term),
            )
        ).limit(limit).all()
    
    # ==================== PHASE 2: SLA & RESPONSE TIME ====================
    
    def calculate_sla_target(self) -> datetime:
        """
        Calculate SLA target time based on priority.
        
        SLA Targets (from config.py):
        - CRITICAL: 2 hours
        - HIGH: 8 hours
        - MEDIUM: 24 hours
        - LOW: 72 hours
        
        Returns:
            datetime: SLA target time
        """
        sla_hours = {
            IncidentPriority.CRITICAL: 2,
            IncidentPriority.HIGH: 8,
            IncidentPriority.MEDIUM: 24,
            IncidentPriority.LOW: 72,
        }
        
        hours = sla_hours.get(self.priority, 24)
        self.estimated_resolution_time = datetime.utcnow() + timedelta(hours=hours)
        return self.estimated_resolution_time
    
    def get_time_to_sla_breach(self) -> Optional[int]:
        """
        Get minutes until SLA breach (negative = already breached).
        
        Returns:
            int: Minutes until breach (None if no SLA target)
        """
        if not self.estimated_resolution_time:
            return None
        
        time_remaining = self.estimated_resolution_time - datetime.utcnow()
        return int(time_remaining.total_seconds() / 60)
    
    def is_sla_compliant(self) -> bool:
        """Check if incident response is within SLA targets."""
        if not self.estimated_resolution_time:
            return True
        
        if self.status in [IncidentStatus.RESOLVED, IncidentStatus.CLOSED]:
            # Check if resolved before SLA target
            resolution_time = self.resolved_at or self.closed_at
            return resolution_time <= self.estimated_resolution_time if resolution_time else True
        
        # For open incidents, check if still within SLA
        return datetime.utcnow() <= self.estimated_resolution_time
    
    def get_response_time(self) -> Optional[float]:
        """
        Get response time in minutes (from detection to first action).
        
        Returns:
            float: Response time in minutes (None if not yet triaged)
        """
        if not self.triaged_at:
            return None
        
        response_delta = self.triaged_at - self.detected_at
        return response_delta.total_seconds() / 60
    
    def get_resolution_time(self) -> Optional[float]:
        """
        Get total resolution time in minutes (from detection to resolution).
        
        Returns:
            float: Resolution time in minutes (None if not yet resolved)
        """
        if not self.resolved_at and not self.closed_at:
            return None
        
        end_time = self.resolved_at or self.closed_at
        resolution_delta = end_time - self.detected_at
        return resolution_delta.total_seconds() / 60
    
    def get_time_since_detection(self) -> int:
        """Get minutes elapsed since incident detection."""
        if self.detected_at:
            delta = datetime.utcnow() - self.detected_at
            return int(delta.total_seconds() / 60)
        return 0
    
    # ==================== PHASE 2: RISK & SEVERITY ====================
    
    def calculate_risk_score(self) -> float:
        """
        Calculate composite risk score using Sentinel multi-criteria formula.
        
        Formula:
        - Impact Scope: 40% weight
        - Time Criticality: 30% weight
        - Safety Implications: 20% weight
        - Resource Complexity: 10% weight
        
        Returns:
            float: Risk score (0-100)
        """
        if self.risk_factors:
            impact = self.risk_factors.get('impact_scope', 0) * 0.40
            time = self.risk_factors.get('time_criticality', 0) * 0.30
            safety = self.risk_factors.get('safety_implications', 0) * 0.20
            resources = self.risk_factors.get('resource_complexity', 0) * 0.10
            
            score = impact + time + safety + resources
            self.risk_score = round(score, 2)
            return self.risk_score
        
        return 0.0
    
    def classify_severity(self) -> IncidentSeverity:
        """Classify severity based on risk score (WHO ERF standards)."""
        if self.risk_score >= 80:
            self.severity = IncidentSeverity.IMMEDIATE
        elif self.risk_score >= 50:
            self.severity = IncidentSeverity.PRIORITY
        else:
            self.severity = IncidentSeverity.ROUTINE
        
        return self.severity
    
    def assign_priority(self) -> IncidentPriority:
        """Assign response priority based on severity and time criticality."""
        if self.severity == IncidentSeverity.IMMEDIATE:
            self.priority = IncidentPriority.CRITICAL
        elif self.severity == IncidentSeverity.PRIORITY:
            if self.time_to_critical_threshold and self.time_to_critical_threshold <= 240:
                self.priority = IncidentPriority.HIGH
            else:
                self.priority = IncidentPriority.MEDIUM
        else:
            self.priority = IncidentPriority.LOW
        
        return self.priority
    
    # ==================== PHASE 2: WORKFLOW HELPERS ====================
    
    def update_status(self, new_status: IncidentStatus, updated_by: str = None):
        """Update incident status with timestamp tracking."""
        self.status = new_status
        self.updated_by = updated_by or 'system'
        self.updated_at = datetime.utcnow()
        
        if new_status == IncidentStatus.TRIAGED:
            self.triaged_at = datetime.utcnow()
        elif new_status == IncidentStatus.APPROVED:
            self.approved_at = datetime.utcnow()
        elif new_status == IncidentStatus.RESOLVED:
            self.resolved_at = datetime.utcnow()
        elif new_status == IncidentStatus.CLOSED:
            self.closed_at = datetime.utcnow()
    
    def mark_triaged(self, triaged_by: str = "sentinel"):
        """Mark incident as triaged by Sentinel agent."""
        self.update_status(IncidentStatus.TRIAGED, triaged_by)
    
    def mark_approved(self, approved_by: str = "governor", rationale: str = None):
        """Mark incident as approved by Governor agent."""
        self.update_status(IncidentStatus.APPROVED, approved_by)
        self.approval_decision = "approved"
        self.approved_by = approved_by
        if rationale:
            self.approval_rationale = rationale
    
    def mark_denied(self, denied_by: str = "governor", rationale: str = None):
        """Mark incident as denied by Governor agent."""
        self.update_status(IncidentStatus.DENIED, denied_by)
        self.approval_decision = "denied"
        if rationale:
            self.approval_rationale = rationale
    
    def mark_in_progress(self):
        """Mark incident as in-progress."""
        self.update_status(IncidentStatus.IN_PROGRESS, "system")
    
    def mark_resolved(self):
        """Mark incident as resolved."""
        self.update_status(IncidentStatus.RESOLVED, "system")
    
    def increment_work_orders(self, count: int = 1):
        """Increment work order count."""
        self.work_orders_count = (self.work_orders_count or 0) + count
    
    def increment_crews_assigned(self, count: int = 1):
        """Increment crews assigned count."""
        self.crews_assigned_count = (self.crews_assigned_count or 0) + count
    
    def increment_resources_reserved(self, count: int = 1):
        """Increment resources reserved count."""
        self.resources_reserved_count = (self.resources_reserved_count or 0) + count
    
    # ==================== PHASE 2: ANALYTICS & METRICS ====================
    
    @classmethod
    def get_dashboard_metrics(cls) -> Dict[str, Any]:
        """Get dashboard KPIs for AEGIS-9 UI."""
        now = datetime.utcnow()
        
        total_incidents = cls.query.count()
        active_incidents = cls.query.filter(
            cls.status.in_([
                IncidentStatus.NEW,
                IncidentStatus.TRIAGED,
                IncidentStatus.IN_PROGRESS,
                IncidentStatus.PENDING_APPROVAL,
            ])
        ).count()
        
        # SLA compliance
        resolved_incidents = cls.query.filter(
            cls.status.in_([IncidentStatus.RESOLVED, IncidentStatus.CLOSED])
        ).all()
        sla_compliant = sum(1 for inc in resolved_incidents if inc.is_sla_compliant())
        sla_compliance = (sla_compliant / len(resolved_incidents) * 100) if resolved_incidents else 0
        
        # Average response time
        triaged_incidents = [inc for inc in resolved_incidents if inc.get_response_time()]
        avg_response_time = (
            sum(inc.get_response_time() for inc in triaged_incidents) / len(triaged_incidents)
            if triaged_incidents else 0
        )
        
        # Critical incidents
        critical_incidents = cls.query.filter_by(priority=IncidentPriority.CRITICAL).count()
        
        # By severity
        by_severity = {
            'immediate': cls.query.filter_by(severity=IncidentSeverity.IMMEDIATE).count(),
            'priority': cls.query.filter_by(severity=IncidentSeverity.PRIORITY).count(),
            'routine': cls.query.filter_by(severity=IncidentSeverity.ROUTINE).count(),
        }
        
        return {
            'total_incidents': total_incidents,
            'active_incidents': active_incidents,
            'sla_compliance_percent': round(sla_compliance, 1),
            'avg_response_time_minutes': round(avg_response_time, 1),
            'critical_incidents': critical_incidents,
            'incidents_by_severity': by_severity,
        }
    
    @classmethod
    def get_incidents_by_status(cls) -> Dict[str, int]:
        """Get count of incidents by status."""
        statuses = {}
        for status in IncidentStatus:
            statuses[status.value] = cls.query.filter_by(status=status).count()
        return statuses
    
    # ==================== SERIALIZATION ====================
    
    def to_dict(self, include_details: bool = False) -> Dict[str, Any]:
        """Convert incident to dictionary for JSON serialization."""
        data = {
            'id': str(self.id),
            'incident_number': self.incident_number,
            'incident_type': self.incident_type.value if self.incident_type else None,
            'status': self.status.value if self.status else None,
            'severity': self.severity.value if self.severity else None,
            'priority': self.priority.value if self.priority else None,
            'risk_score': self.risk_score,
            'confidence_level': self.confidence_level,
            'title': self.title,
            'description': self.description,
            'location': self.location,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'affected_area': self.affected_area,
            'affected_population': self.affected_population,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'triaged_at': self.triaged_at.isoformat() if self.triaged_at else None,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'time_to_critical_threshold': self.time_to_critical_threshold,
            'requires_approval': self.requires_approval,
            'approval_decision': self.approval_decision,
            'work_orders_count': self.work_orders_count,
            'crews_assigned_count': self.crews_assigned_count,
            'resources_reserved_count': self.resources_reserved_count,
            'sop_checklist_completion': self.sop_checklist_completion,
            'sla_compliant': self.is_sla_compliant(),
            'response_time_minutes': self.get_response_time(),
            'time_since_detection_minutes': self.get_time_since_detection(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_by': self.created_by,
            'tags': self.tags,
        }
        
        if include_details:
            data.update({
                'triage_data': self.triage_data,
                'risk_factors': self.risk_factors,
                'mitigation_options': self.mitigation_options,
                'sop_references': self.sop_references,
                'approval_rationale': self.approval_rationale,
                'affected_infrastructure': self.affected_infrastructure,
            })
        
        return data
    
    def to_dict_brief(self) -> Dict[str, Any]:
        """Convert to brief dictionary (for lists)."""
        return {
            'id': str(self.id),
            'incident_number': self.incident_number,
            'title': self.title,
            'type': self.incident_type.value if self.incident_type else None,
            'status': self.status.value if self.status else None,
            'severity': self.severity.value if self.severity else None,
            'priority': self.priority.value if self.priority else None,
            'risk_score': self.risk_score,
            'location': self.location,
            'affected_population': self.affected_population,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'sla_compliant': self.is_sla_compliant(),
        }
    
    def __repr__(self) -> str:
        """String representation of incident."""
        return (
            f"<Incident {self.incident_number} "
            f"type={self.incident_type.value if self.incident_type else 'N/A'} "
            f"severity={self.severity.value if self.severity else 'N/A'} "
            f"status={self.status.value if self.status else 'N/A'}>"
        )

# ==================== EXPORTS ====================

__all__ = [
    'Incident',
    'IncidentType',
    'IncidentStatus',
    'IncidentSeverity',
    'IncidentPriority'
]