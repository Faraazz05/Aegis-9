# models/work_order.py
"""
AEGIS-9 Work Order Model (Enhanced - Phase 2)

Represents detailed task assignments created by the Planner agent and
assigned to crews by the Scheduler agent. Work orders transform high-level
incident responses into executable field procedures with safety protocols,
resource requirements, and SOP-based step-by-step instructions.

Author: AEGIS-9 Development Team
Version: 2.0.0 (Phase 2 Enhanced)
"""

import uuid
import enum
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime,
    Boolean, JSON, Enum as SQLEnum, ForeignKey, Index, and_
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import db

# ==================== ENUMS ====================

class WorkOrderType(str, enum.Enum):
    """Work order type taxonomy based on Planner agent templates."""
    EMERGENCY = "emergency"
    REPAIR = "repair"
    MAINTENANCE = "maintenance"
    INSPECTION = "inspection"
    CONSTRUCTION = "construction"
    TRACKING = "tracking"
    RESTORATION = "restoration"
    COMPLIANCE = "compliance"

class WorkOrderStatus(str, enum.Enum):
    """Work order lifecycle status."""
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    ASSIGNED = "assigned"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    VERIFIED = "verified"
    CANCELLED = "cancelled"

class WorkOrderPriority(str, enum.Enum):
    """Priority classification aligned with SLA targets."""
    IMMEDIATE = "immediate"   # P1: 4 hour SLA
    HIGH = "high"             # P2: 24 hour SLA
    MEDIUM = "medium"         # P3: 1 week SLA
    LOW = "low"               # P4: 1 month SLA

class SafetyLevel(str, enum.Enum):
    """Safety risk classification for work orders."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# ==================== WORK ORDER MODEL ====================

class WorkOrder(db.Model):
    """
    Detailed task assignment created by Planner agent.
    Phase 2 enhanced with query methods and analytics.
    """

    __tablename__ = 'work_orders'

    # ==================== PRIMARY FIELDS ====================

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique work order identifier (UUID)"
    )

    work_order_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable WO ID (e.g., WO-2025-0001)"
    )

    # ==================== RELATIONSHIPS ====================

    incident_id = Column(
        UUID(as_uuid=True),
        ForeignKey('incidents.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
        comment="Parent incident that triggered this work order"
    )

    incident = relationship(
        'Incident',
        back_populates='work_orders'
    )

    assigned_crew_id = Column(
        UUID(as_uuid=True),
        ForeignKey('crews.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
        comment="Crew assigned by Scheduler agent"
    )

    crew = relationship(
        'Crew',
        back_populates='work_orders',
        foreign_keys=[assigned_crew_id]
    )

    # ==================== CLASSIFICATION ====================

    work_order_type = Column(
        SQLEnum(WorkOrderType),
        nullable=False,
        index=True,
        comment="Work order type from Planner templates"
    )

    status = Column(
        SQLEnum(WorkOrderStatus),
        nullable=False,
        default=WorkOrderStatus.DRAFT,
        index=True,
        comment="Current lifecycle status"
    )

    priority = Column(
        SQLEnum(WorkOrderPriority),
        nullable=False,
        index=True,
        comment="Priority level for SLA tracking"
    )

    safety_level = Column(
        SQLEnum(SafetyLevel),
        nullable=False,
        default=SafetyLevel.MEDIUM,
        comment="Safety risk classification"
    )

    # ==================== DESCRIPTION ====================

    title = Column(
        String(255),
        nullable=False,
        comment="Brief work order title"
    )

    description = Column(
        Text,
        nullable=False,
        comment="Detailed work description from Planner"
    )

    situation_assessment = Column(
        Text,
        nullable=True,
        comment="APPA ASSESS phase - current conditions and hazards"
    )

    # ==================== PROCEDURE STEPS ====================

    steps = Column(
        JSON,
        nullable=False,
        comment="Numbered step-by-step procedure from SOPs"
    )

    conditional_branches = Column(
        JSON,
        nullable=True,
        comment="IF/THEN/ELSE decision logic for field observations"
    )

    # ==================== RESOURCE REQUIREMENTS ====================

    resources_needed = Column(
        JSON,
        nullable=False,
        comment="Complete resource requirements"
    )

    required_qualifications = Column(
        JSON,
        nullable=True,
        comment="Crew certifications/licenses required"
    )

    required_equipment = Column(
        JSON,
        nullable=True,
        comment="Specialized equipment list"
    )

    resource_constraints = Column(
        JSON,
        nullable=True,
        comment="Resource conflicts and mitigation strategies"
    )

    # ==================== SAFETY PROTOCOLS ====================

    safety_checklist = Column(
        JSON,
        nullable=False,
        comment="Comprehensive safety protocols"
    )

    safety_briefing_duration = Column(
        Integer,
        nullable=True,
        comment="Required safety briefing time (minutes)"
    )

    hazards_identified = Column(
        JSON,
        nullable=True,
        comment="Specific hazards present at work site"
    )

    # ==================== SCHEDULE & TIMING ====================

    estimated_duration = Column(
        Integer,
        nullable=False,
        comment="Estimated work duration (minutes)"
    )

    actual_duration = Column(
        Integer,
        nullable=True,
        comment="Actual time taken (minutes)"
    )

    scheduled_start = Column(
        DateTime,
        nullable=True,
        index=True,
        comment="Scheduler assigned start time"
    )

    scheduled_end = Column(
        DateTime,
        nullable=True,
        comment="Scheduler assigned end time"
    )

    actual_start = Column(
        DateTime,
        nullable=True,
        comment="When crew actually started work"
    )

    actual_end = Column(
        DateTime,
        nullable=True,
        comment="When crew actually completed work"
    )

    target_completion = Column(
        DateTime,
        nullable=False,
        index=True,
        comment="SLA deadline for completion"
    )

    buffer_time = Column(
        Integer,
        nullable=True,
        comment="Schedule buffer before deadline (minutes)"
    )

    # ==================== LOCATION ====================

    location = Column(
        String(500),
        nullable=False,
        comment="Work site location"
    )

    latitude = Column(
        Float,
        nullable=True,
        comment="Work site latitude"
    )

    longitude = Column(
        Float,
        nullable=True,
        comment="Work site longitude"
    )

    travel_time = Column(
        Integer,
        nullable=True,
        comment="Estimated travel time to site (minutes)"
    )

    site_contact = Column(
        String(255),
        nullable=True,
        comment="On-site contact person and phone"
    )

    # ==================== DEPENDENCIES & SEQUENCING ====================

    prerequisite_work_orders = Column(
        JSON,
        nullable=True,
        comment="Work orders that must complete before this one"
    )

    follow_on_work_orders = Column(
        JSON,
        nullable=True,
        comment="Work orders that depend on this one completing"
    )

    sequence_number = Column(
        Integer,
        nullable=True,
        comment="Order in multi-work-order sequence"
    )

    is_critical_path = Column(
        Boolean,
        default=False,
        comment="Whether this WO is on critical path"
    )

    parallel_execution_possible = Column(
        Boolean,
        default=True,
        comment="Whether this WO can execute in parallel with others"
    )

    # ==================== VERIFICATION & COMPLETION ====================

    verification_checklist = Column(
        JSON,
        nullable=False,
        comment="Success criteria that must be confirmed"
    )

    completion_notes = Column(
        Text,
        nullable=True,
        comment="Crew notes on work completed"
    )

    deviations_from_plan = Column(
        Text,
        nullable=True,
        comment="Any deviations from original procedure"
    )

    completed_by = Column(
        String(100),
        nullable=True,
        comment="Crew chief who completed the work"
    )

    verified_by = Column(
        String(100),
        nullable=True,
        comment="Supervisor who verified completion"
    )

    verification_timestamp = Column(
        DateTime,
        nullable=True,
        comment="When completion was verified"
    )

    # ==================== SOP REFERENCES ====================

    sop_references = Column(
        JSON,
        nullable=False,
        comment="SOPs cited in procedure generation"
    )

    sop_coverage_score = Column(
        Float,
        nullable=True,
        comment="How well SOPs cover this scenario (0-1)"
    )

    knowledge_gaps = Column(
        JSON,
        nullable=True,
        comment="Novel scenarios not covered by SOPs"
    )

    # ==================== AGENT TRACKING ====================

    created_by = Column(
        String(100),
        nullable=False,
        default='planner',
        comment="Agent that created work order"
    )

    assigned_by = Column(
        String(100),
        nullable=True,
        comment="Agent that assigned crew"
    )

    approved_by = Column(
        String(100),
        nullable=True,
        comment="Agent/user who approved"
    )

    template_used = Column(
        String(100),
        nullable=True,
        comment="Planner template used"
    )

    # ==================== COORDINATION ====================

    coordination_requirements = Column(
        JSON,
        nullable=True,
        comment="Coordination with other teams/organizations"
    )

    communication_protocol = Column(
        JSON,
        nullable=True,
        comment="Required communication procedures"
    )

    # ==================== METRICS & TRACKING ====================

    sla_status = Column(
        String(50),
        nullable=True,
        comment="SLA compliance status"
    )

    progress_percentage = Column(
        Float,
        default=0.0,
        comment="Work completion percentage (0-100)"
    )

    delay_minutes = Column(
        Integer,
        default=0,
        comment="Minutes delayed from scheduled timeline"
    )

    cost_estimate = Column(
        Float,
        nullable=True,
        comment="Estimated cost (labor + materials + equipment)"
    )

    actual_cost = Column(
        Float,
        nullable=True,
        comment="Actual cost incurred"
    )

    # ==================== METADATA ====================

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="When work order was created"
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="When work order was last updated"
    )

    assigned_at = Column(
        DateTime,
        nullable=True,
        comment="When crew was assigned"
    )

    acknowledged_at = Column(
        DateTime,
        nullable=True,
        comment="When crew acknowledged assignment"
    )

    tags = Column(
        JSON,
        nullable=True,
        comment="Tags for categorization"
    )

    work_order_metadata = Column(
        JSON,
        nullable=True,
        comment="Additional flexible metadata"
    )

    # ==================== RELATIONSHIPS ====================

    audit_logs = relationship(
        'AuditLog',
        back_populates='work_order',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    reservations = relationship(
        'Reservation',
        back_populates='work_order',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    # ==================== INDEXES ====================

    __table_args__ = (
        Index('idx_wo_status_priority', 'status', 'priority'),
        Index('idx_wo_incident_crew', 'incident_id', 'assigned_crew_id'),
        Index('idx_wo_scheduled_start', 'scheduled_start'),
        Index('idx_wo_target_completion', 'target_completion'),
        {'comment': 'Work orders created by Planner, assigned by Scheduler'}
    )

    # ==================== INITIALIZATION ====================

    def __init__(self, **kwargs):
        """Initialize work order with auto-generated WO number."""
        super().__init__(**kwargs)
        if not self.work_order_number:
            self.work_order_number = self.generate_wo_number()

    @staticmethod
    def generate_wo_number() -> str:
        """Generate human-readable work order number: WO-YYYY-NNNN"""
        now = datetime.utcnow()
        year = now.year
        year_start = datetime(year, 1, 1)
        count = WorkOrder.query.filter(WorkOrder.created_at >= year_start).count()
        return f"WO-{year}-{count + 1:04d}"

    # ==================== PHASE 2: QUERY METHODS ====================

    @classmethod
    def find_by_status(cls, status: WorkOrderStatus, limit: int = 100) -> List['WorkOrder']:
        """Find work orders by status."""
        return cls.query.filter_by(status=status).limit(limit).all()

    @classmethod
    def find_by_priority(cls, priority: WorkOrderPriority, limit: int = 100) -> List['WorkOrder']:
        """Find work orders by priority."""
        return cls.query.filter_by(priority=priority).limit(limit).all()

    @classmethod
    def find_by_incident(cls, incident_id: uuid.UUID, limit: int = 100) -> List['WorkOrder']:
        """Find all work orders for an incident."""
        return cls.query.filter_by(incident_id=incident_id).limit(limit).all()

    @classmethod
    def find_by_crew(cls, crew_id: uuid.UUID, limit: int = 100) -> List['WorkOrder']:
        """Find all work orders assigned to a crew."""
        return cls.query.filter_by(assigned_crew_id=crew_id).limit(limit).all()

    @classmethod
    def find_sla_at_risk(cls) -> List['WorkOrder']:
        """Find work orders at risk of SLA breach."""
        now = datetime.utcnow()
        return cls.query.filter(
            and_(
                cls.status.notin_([WorkOrderStatus.COMPLETED, WorkOrderStatus.VERIFIED, WorkOrderStatus.CANCELLED]),
                cls.target_completion < (now + timedelta(hours=1)),
                cls.target_completion > now
            )
        ).all()

    @classmethod
    def find_overdue(cls) -> List['WorkOrder']:
        """Find work orders that have missed SLA."""
        now = datetime.utcnow()
        return cls.query.filter(
            and_(
                cls.status.notin_([WorkOrderStatus.COMPLETED, WorkOrderStatus.VERIFIED]),
                cls.target_completion < now
            )
        ).all()

    @classmethod
    def find_unassigned(cls) -> List['WorkOrder']:
        """Find work orders not yet assigned to a crew."""
        return cls.query.filter_by(assigned_crew_id=None).filter(
            cls.status.in_([WorkOrderStatus.APPROVED, WorkOrderStatus.PENDING_APPROVAL])
        ).all()

    @classmethod
    def find_in_progress(cls) -> List['WorkOrder']:
        """Find all active work orders."""
        return cls.query.filter_by(status=WorkOrderStatus.IN_PROGRESS).all()

    @classmethod
    def find_by_type(cls, wo_type: WorkOrderType, limit: int = 100) -> List['WorkOrder']:
        """Find work orders by type."""
        return cls.query.filter_by(work_order_type=wo_type).limit(limit).all()

    @classmethod
    def find_by_location(cls, location: str, limit: int = 100) -> List['WorkOrder']:
        """Find work orders by location (substring match)."""
        return cls.query.filter(cls.location.ilike(f"%{location}%")).limit(limit).all()

    @classmethod
    def find_by_date_range(cls, start_date: datetime, end_date: datetime) -> List['WorkOrder']:
        """Find work orders scheduled within date range."""
        return cls.query.filter(
            and_(
                cls.scheduled_start >= start_date,
                cls.scheduled_start <= end_date
            )
        ).all()

    @classmethod
    def find_on_critical_path(cls) -> List['WorkOrder']:
        """Find work orders on critical path (impact overall timeline)."""
        return cls.query.filter_by(is_critical_path=True).all()

    # ==================== PHASE 2: SLA & TIMING ====================

    def calculate_sla_target(self) -> datetime:
        """Calculate SLA target time based on priority."""
        sla_hours = {
            WorkOrderPriority.IMMEDIATE: 4,
            WorkOrderPriority.HIGH: 24,
            WorkOrderPriority.MEDIUM: 7 * 24,  # 1 week
            WorkOrderPriority.LOW: 30 * 24,    # 1 month
        }
        hours = sla_hours.get(self.priority, 24)
        self.target_completion = datetime.utcnow() + timedelta(hours=hours)
        return self.target_completion

    def get_time_to_sla_breach(self) -> Optional[int]:
        """Get minutes until SLA breach (negative = already breached)."""
        if not self.target_completion:
            return None
        time_remaining = self.target_completion - datetime.utcnow()
        return int(time_remaining.total_seconds() / 60)

    def is_sla_compliant(self) -> bool:
        """Check if work order is within SLA."""
        if not self.target_completion:
            return True
        if self.status in [WorkOrderStatus.COMPLETED, WorkOrderStatus.VERIFIED]:
            end_time = self.actual_end or self.verification_timestamp
            return end_time <= self.target_completion if end_time else True
        return datetime.utcnow() <= self.target_completion

    def calculate_estimated_completion(self) -> datetime:
        """Calculate estimated completion time."""
        start = self.scheduled_start or datetime.utcnow()
        total_minutes = self.estimated_duration
        if self.safety_briefing_duration:
            total_minutes += self.safety_briefing_duration
        if self.travel_time:
            total_minutes += self.travel_time
        if self.buffer_time:
            total_minutes += self.buffer_time
        return start + timedelta(minutes=total_minutes)

    def get_elapsed_time(self) -> Optional[int]:
        """Get minutes elapsed since work started."""
        if not self.actual_start:
            return None
        end_time = self.actual_end or datetime.utcnow()
        return int((end_time - self.actual_start).total_seconds() / 60)

    # ==================== PHASE 2: WORKFLOW ====================

    def update_sla_status(self) -> str:
        """Update SLA status based on current state."""
        if not self.target_completion:
            self.sla_status = 'unknown'
            return self.sla_status
        now = datetime.utcnow()
        time_remaining = (self.target_completion - now).total_seconds() / 60
        if self.status in [WorkOrderStatus.COMPLETED, WorkOrderStatus.VERIFIED]:
            self.sla_status = 'met' if self.is_sla_compliant() else 'violated'
        elif time_remaining < 0:
            self.sla_status = 'violated'
        elif time_remaining < 60:
            self.sla_status = 'at_risk'
        elif time_remaining < 120:
            self.sla_status = 'watch'
        else:
            self.sla_status = 'on_track'
        return self.sla_status

    def calculate_progress(self) -> float:
        """Calculate work completion percentage based on verified steps."""
        if not self.verification_checklist:
            return 0.0
        total_items = len(self.verification_checklist)
        if total_items == 0:
            return 0.0
        completed = sum(1 for item in self.verification_checklist if item.get('verified', False))
        self.progress_percentage = (completed / total_items) * 100
        return self.progress_percentage

    def assign_crew(self, crew_id: uuid.UUID, assigned_by: str = 'scheduler'):
        """Assign crew to work order."""
        self.assigned_crew_id = crew_id
        self.assigned_by = assigned_by
        self.assigned_at = datetime.utcnow()
        self.status = WorkOrderStatus.ASSIGNED
        self.updated_at = datetime.utcnow()

    def acknowledge(self, crew_chief: str):
        """Mark work order as acknowledged by crew."""
        self.status = WorkOrderStatus.ACKNOWLEDGED
        self.acknowledged_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def start_work(self):
        """Mark work order as in progress."""
        self.status = WorkOrderStatus.IN_PROGRESS
        self.actual_start = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def hold_work(self, reason: str = None):
        """Hold work order execution."""
        self.status = WorkOrderStatus.ON_HOLD
        if reason:
            self.completion_notes = f"On Hold: {reason}"
        self.updated_at = datetime.utcnow()

    def resume_work(self):
        """Resume held work order."""
        self.status = WorkOrderStatus.IN_PROGRESS
        self.updated_at = datetime.utcnow()

    def complete_work(self, completed_by: str, notes: str = None):
        """Mark work order as completed."""
        self.status = WorkOrderStatus.COMPLETED
        self.actual_end = datetime.utcnow()
        self.completed_by = completed_by
        self.completion_notes = notes
        self.updated_at = datetime.utcnow()
        if self.actual_start:
            duration = (self.actual_end - self.actual_start).total_seconds() / 60
            self.actual_duration = int(duration)
        self.update_sla_status()

    def verify_completion(self, verified_by: str):
        """Verify work order completion."""
        self.status = WorkOrderStatus.VERIFIED
        self.verified_by = verified_by
        self.verification_timestamp = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.progress_percentage = 100.0
        self.update_sla_status()

    def cancel(self, reason: str = None):
        """Cancel work order."""
        self.status = WorkOrderStatus.CANCELLED
        if reason:
            self.completion_notes = f"Cancelled: {reason}"
        self.updated_at = datetime.utcnow()

    # ==================== PHASE 2: ANALYTICS ====================

    @classmethod
    def get_dashboard_metrics(cls) -> Dict[str, Any]:
        """Get dashboard KPIs for AEGIS-9 UI."""
        total_wos = cls.query.count()
        pending = cls.query.filter_by(status=WorkOrderStatus.PENDING_APPROVAL).count()
        assigned = cls.query.filter_by(status=WorkOrderStatus.ASSIGNED).count()
        in_progress = cls.query.filter_by(status=WorkOrderStatus.IN_PROGRESS).count()
        completed = cls.query.filter_by(status=WorkOrderStatus.COMPLETED).count()
        verified = cls.query.filter_by(status=WorkOrderStatus.VERIFIED).count()
        all_completed = cls.query.filter(
            cls.status.in_([WorkOrderStatus.COMPLETED, WorkOrderStatus.VERIFIED])
        ).all()
        sla_compliant = sum(1 for wo in all_completed if wo.is_sla_compliant())
        sla_percent = (sla_compliant / len(all_completed) * 100) if all_completed else 0
        durations = [wo.actual_duration for wo in all_completed if wo.actual_duration]
        avg_duration = (sum(durations) / len(durations)) if durations else 0
        return {
            'total_work_orders': total_wos,
            'pending_approval': pending,
            'assigned': assigned,
            'in_progress': in_progress,
            'completed': completed,
            'verified': verified,
            'sla_compliance_percent': round(sla_percent, 1),
            'avg_duration_minutes': round(avg_duration, 1),
            'at_risk_count': len(cls.find_sla_at_risk()),
            'overdue_count': len(cls.find_overdue()),
        }

    @classmethod
    def get_workorders_by_status(cls) -> Dict[str, int]:
        """Get count of work orders by status."""
        statuses: Dict[str, int] = {}
        for status in WorkOrderStatus:
            statuses[status.value] = cls.query.filter_by(status=status).count()
        return statuses

    # ==================== SERIALIZATION ====================

    def to_dict(self, include_details: bool = False) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data: Dict[str, Any] = {
            'id': str(self.id),
            'work_order_number': self.work_order_number,
            'incident_id': str(self.incident_id),
            'assigned_crew_id': str(self.assigned_crew_id) if self.assigned_crew_id else None,
            'work_order_type': self.work_order_type.value if self.work_order_type else None,
            'status': self.status.value if self.status else None,
            'priority': self.priority.value if self.priority else None,
            'safety_level': self.safety_level.value if self.safety_level else None,
            'title': self.title,
            'description': self.description,
            'estimated_duration': self.estimated_duration,
            'actual_duration': self.actual_duration,
            'scheduled_start': self.scheduled_start.isoformat() if self.scheduled_start else None,
            'target_completion': self.target_completion.isoformat() if self.target_completion else None,
            'location': self.location,
            'sla_status': self.sla_status,
            'progress_percentage': self.progress_percentage,
            'is_critical_path': self.is_critical_path,
            'created_by': self.created_by,
            'assigned_by': self.assigned_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_details:
            data.update({
                'steps': self.steps,
                'resources_needed': self.resources_needed,
                'safety_checklist': self.safety_checklist,
                'verification_checklist': self.verification_checklist,
                'sop_references': self.sop_references,
                'completion_notes': self.completion_notes,
                'deviations_from_plan': self.deviations_from_plan,
            })
        return data

    def to_dict_brief(self) -> Dict[str, Any]:
        """Convert to brief dictionary (for lists)."""
        return {
            'id': str(self.id),
            'work_order_number': self.work_order_number,
            'incident_id': str(self.incident_id),
            'title': self.title,
            'type': self.work_order_type.value if self.work_order_type else None,
            'status': self.status.value if self.status else None,
            'priority': self.priority.value if self.priority else None,
            'location': self.location,
            'scheduled_start': self.scheduled_start.isoformat() if self.scheduled_start else None,
            'progress_percentage': self.progress_percentage,
            'sla_status': self.sla_status,
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<WorkOrder {self.work_order_number} "
            f"type={self.work_order_type.value if self.work_order_type else 'N/A'} "
            f"status={self.status.value if self.status else 'N/A'} "
            f"priority={self.priority.value if self.priority else 'N/A'}>"
        )

__all__ = [
    'WorkOrder',
    'WorkOrderType',
    'WorkOrderStatus',
    'WorkOrderPriority',
    'SafetyLevel'
]
