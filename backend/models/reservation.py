# models/reservation.py
"""
AEGIS-9 Reservation Model

Represents equipment and material reservations made by the Supply agent
and coordinated with the Scheduler agent. Ensures resource allocation across
multiple work orders without conflicts, with real-time availability tracking
and FEMA-compliant audit trails.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime, 
    Boolean, JSON, Enum as SQLEnum, ForeignKey, Index, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import db
import enum


# ==================== ENUMS ====================

class ResourceType(str, enum.Enum):
    """
    Types of resources that can be reserved.
    Reference: Supply Agent inventory categorization
    """
    EQUIPMENT = "equipment"          # Reusable equipment (thermal cameras, tools)
    MATERIAL = "material"            # Consumable materials (parts, supplies)
    VEHICLE = "vehicle"              # Service vehicles and mobile equipment
    TOOL = "tool"                    # General tools and instruments
    SAFETY_EQUIPMENT = "safety_equipment"  # PPE and safety gear
    SPECIALIZED_EQUIPMENT = "specialized_equipment"  # High-value specialized items


class ReservationStatus(str, enum.Enum):
    """
    Reservation lifecycle status.
    Reference: Supply Agent Section 3.3 reservation procedures
    """
    PENDING = "pending"              # Reservation requested, awaiting confirmation
    RESERVED = "reserved"            # Reserved, awaiting pickup/allocation
    ALLOCATED = "allocated"          # Picked up by crew, in use
    IN_TRANSIT = "in_transit"        # In transit between locations
    IN_USE = "in_use"                # Currently being used on job site
    RETURNED = "returned"            # Returned to inventory
    TRANSFERRED = "transferred"      # Transferred directly to another crew
    EXPIRED = "expired"              # Reservation expired (not picked up in time)
    CANCELLED = "cancelled"          # Reservation cancelled before use


class PriorityLevel(str, enum.Enum):
    """
    Reservation priority for conflict resolution.
    Reference: Scheduler SLA prioritization
    """
    IMMEDIATE = "immediate"          # P1: Critical, 4-hour SLA
    HIGH = "high"                    # P2: High priority, 24-hour SLA
    MEDIUM = "medium"                # P3: Medium priority, 1-week SLA
    LOW = "low"                      # P4: Low priority, 1-month SLA


class ProcurementMethod(str, enum.Enum):
    """
    How resource was obtained.
    Reference: Supply Agent three-tier fulfillment
    """
    INVENTORY = "inventory"          # From existing inventory
    EMERGENCY_PROCUREMENT = "emergency_procurement"  # Expedited vendor purchase
    RENTAL = "rental"                # Equipment rental
    MUTUAL_AID = "mutual_aid"        # Borrowed from partner organization
    SUBSTITUTE = "substitute"        # Alternative equivalent item


# ==================== RESERVATION MODEL ====================

class Reservation(db.Model):
    """
    Resource reservation model managed by Supply and Scheduler agents.
    
    The Supply agent creates reservations when resources are allocated to
    work orders. The Scheduler coordinates equipment reservations with crew
    assignments to prevent conflicts and optimize resource utilization.
    """
    
    __tablename__ = 'reservations'
    
    # ==================== PRIMARY FIELDS ====================
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique reservation identifier (UUID)"
    )
    
    reservation_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable reservation ID (RES-YYYY-MMDD-NNN)"
    )
    
    # ==================== RESOURCE IDENTIFICATION ====================
    
    resource_type = Column(
        SQLEnum(ResourceType),
        nullable=False,
        index=True,
        comment="Type of resource reserved"
    )
    
    item_id = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Inventory item ID for tracked equipment (e.g., THERM-CAM-12)"
    )
    
    item_name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Resource name/description"
    )
    
    part_number = Column(
        String(100),
        nullable=True,
        comment="Manufacturer part number or SKU"
    )
    
    specifications = Column(
        JSON,
        nullable=True,
        comment="Technical specifications and requirements"
    )
    # Format: {
    #   "model": "FLIR E75",
    #   "temperature_range": "-20°C to 650°C",
    #   "resolution": "320x240",
    #   "calibration_date": "2025-08-15"
    # }
    
    quantity = Column(
        Integer,
        nullable=False,
        default=1,
        comment="Quantity reserved"
    )
    
    unit = Column(
        String(50),
        nullable=True,
        comment="Unit of measurement (pieces, gallons, feet, etc.)"
    )
    
    # ==================== RELATIONSHIPS ====================
    
    work_order_id = Column(
        UUID(as_uuid=True),
        ForeignKey('work_orders.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
        comment="Work order this reservation supports"
    )
    
    work_order = relationship(
        'WorkOrder',
        back_populates='reservations'
    )
    
    crew_id = Column(
        UUID(as_uuid=True),
        ForeignKey('crews.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
        comment="Crew assigned to use this resource"
    )
    
    crew = relationship(
        'Crew'
    )
    
    # ==================== RESERVATION DETAILS ====================
    
    status = Column(
        SQLEnum(ReservationStatus),
        nullable=False,
        default=ReservationStatus.PENDING,
        index=True,
        comment="Current reservation status"
    )
    
    priority = Column(
        SQLEnum(PriorityLevel),
        nullable=False,
        default=PriorityLevel.MEDIUM,
        index=True,
        comment="Reservation priority for conflict resolution"
    )
    
    is_critical = Column(
        Boolean,
        default=False,
        comment="Whether work order cannot start without this resource"
    )
    
    is_contingency = Column(
        Boolean,
        default=False,
        comment="Whether resource is needed only if condition met"
    )
    
    contingency_condition = Column(
        Text,
        nullable=True,
        comment="Condition that triggers need for contingency resource"
    )
    # Example: "Only if transformer inspection reveals damage requiring replacement"
    
    # ==================== TEMPORAL DATA ====================
    
    reserved_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
        comment="When reservation was created"
    )
    
    needed_by = Column(
        DateTime,
        nullable=False,
        index=True,
        comment="When crew needs this resource (job start time)"
    )
    
    required_until = Column(
        DateTime,
        nullable=True,
        comment="When resource can be returned (estimated job end time)"
    )
    
    pickup_deadline = Column(
        DateTime,
        nullable=True,
        comment="Latest time resource can be picked up"
    )
    
    allocated_at = Column(
        DateTime,
        nullable=True,
        comment="When resource was picked up by crew"
    )
    
    returned_at = Column(
        DateTime,
        nullable=True,
        comment="When resource was returned to inventory"
    )
    
    expiry_time = Column(
        DateTime,
        nullable=True,
        comment="When reservation expires if not picked up"
    )
    
    # ==================== AGENT TRACKING ====================
    
    reserved_by = Column(
        String(100),
        nullable=False,
        default='supply',
        comment="Agent that created reservation (usually 'supply')"
    )
    
    approved_by = Column(
        String(100),
        nullable=True,
        comment="Agent/user who approved procurement (if needed)"
    )
    
    assigned_by = Column(
        String(100),
        nullable=True,
        comment="Agent that assigned to crew (usually 'scheduler')"
    )
    
    # ==================== LOCATION & LOGISTICS ====================
    
    current_location = Column(
        String(500),
        nullable=True,
        comment="Current physical location of resource"
    )
    
    pickup_location = Column(
        String(500),
        nullable=True,
        comment="Where crew should pick up resource"
    )
    # Format: "Equipment Yard, Building A, Bay 3, Shelf 2B"
    
    pickup_instructions = Column(
        Text,
        nullable=True,
        comment="Detailed pickup instructions for crew"
    )
    
    delivery_location = Column(
        String(500),
        nullable=True,
        comment="Where resource should be delivered (if direct delivery)"
    )
    
    return_location = Column(
        String(500),
        nullable=True,
        comment="Where resource should be returned after use"
    )
    
    # ==================== PROCUREMENT DATA ====================
    
    procurement_method = Column(
        SQLEnum(ProcurementMethod),
        nullable=False,
        default=ProcurementMethod.INVENTORY,
        comment="How resource was obtained"
    )
    
    procurement_id = Column(
        String(100),
        nullable=True,
        comment="Reference to procurement record (PROC-YYYY-MMDD-NNN)"
    )
    
    vendor_name = Column(
        String(255),
        nullable=True,
        comment="Vendor name if procured externally"
    )
    
    vendor_contact = Column(
        String(100),
        nullable=True,
        comment="Vendor emergency contact"
    )
    
    vendor_order_number = Column(
        String(100),
        nullable=True,
        comment="Vendor order/tracking number"
    )
    
    delivery_eta = Column(
        DateTime,
        nullable=True,
        comment="Expected delivery time for procured items"
    )
    
    delivery_option = Column(
        String(100),
        nullable=True,
        comment="Delivery speed (rush_2hr, standard_4hr, next_day)"
    )
    
    # ==================== FINANCIAL DATA ====================
    
    unit_cost = Column(
        Float,
        nullable=True,
        comment="Cost per unit (for FEMA reimbursement)"
    )
    
    total_cost = Column(
        Float,
        nullable=True,
        comment="Total cost (unit_cost * quantity)"
    )
    
    rental_rate = Column(
        Float,
        nullable=True,
        comment="Rental rate per day (if rental)"
    )
    
    rental_duration_days = Column(
        Integer,
        nullable=True,
        comment="Rental duration in days"
    )
    
    rental_total_cost = Column(
        Float,
        nullable=True,
        comment="Total rental cost calculated"
    )
    
    fema_eligible = Column(
        Boolean,
        default=True,
        comment="Whether cost qualifies for FEMA reimbursement"
    )
    
    budget_code = Column(
        String(100),
        nullable=True,
        comment="Budget category code"
    )
    
    approval_authority = Column(
        String(100),
        nullable=True,
        comment="Financial approval authority (auto_5k, supervisor_25k, executive)"
    )
    
    # ==================== MUTUAL AID ====================
    
    mutual_aid_organization = Column(
        String(255),
        nullable=True,
        comment="Organization providing mutual aid resource"
    )
    
    mutual_aid_agreement_id = Column(
        String(100),
        nullable=True,
        comment="Mutual aid agreement reference"
    )
    
    mutual_aid_return_deadline = Column(
        DateTime,
        nullable=True,
        comment="When borrowed resource must be returned"
    )
    
    # ==================== CONFLICT MANAGEMENT ====================
    
    has_conflict = Column(
        Boolean,
        default=False,
        comment="Whether reservation has scheduling conflict"
    )
    
    conflict_description = Column(
        Text,
        nullable=True,
        comment="Description of scheduling conflict"
    )
    # Example: "Thermal camera needed by WO-1001 at 2:00 PM and WO-1003 at 2:00 PM"
    
    conflict_resolution = Column(
        Text,
        nullable=True,
        comment="How conflict was resolved"
    )
    # Example: "Rented second thermal camera. Cost: $150/day"
    
    alternative_resource = Column(
        String(255),
        nullable=True,
        comment="Alternative resource used (if substitution)"
    )
    
    # ==================== USAGE TRACKING ====================
    
    actual_pickup_time = Column(
        DateTime,
        nullable=True,
        comment="When crew actually picked up resource"
    )
    
    actual_return_time = Column(
        DateTime,
        nullable=True,
        comment="When crew actually returned resource"
    )
    
    actual_duration_hours = Column(
        Float,
        nullable=True,
        comment="Actual usage duration in hours"
    )
    
    usage_notes = Column(
        Text,
        nullable=True,
        comment="Notes from crew about resource usage"
    )
    
    condition_on_return = Column(
        String(100),
        nullable=True,
        comment="Condition when returned (good, damaged, needs_maintenance)"
    )
    
    damage_report = Column(
        Text,
        nullable=True,
        comment="Description of any damage"
    )
    
    # ==================== TRANSFER DATA ====================
    
    transferred_to_crew_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="Crew ID if resource transferred directly to another crew"
    )
    
    transferred_to_work_order_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="Work order ID if resource transferred"
    )
    
    transfer_reason = Column(
        Text,
        nullable=True,
        comment="Reason for direct crew-to-crew transfer"
    )
    # Example: "Crew A site 2 miles from Crew B site. Direct transfer saves 45 minutes vs warehouse return"
    
    # ==================== METADATA ====================
    
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Reservation record creation timestamp"
    )
    
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last update timestamp"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional notes about reservation"
    )
    
    tags = Column(
        JSON,
        nullable=True,
        comment="Tags for categorization"
    )
    
    reserve_metadata = Column(
        JSON,
        nullable=True,
        comment="Additional flexible metadata"
    )
    
    # ==================== INDEXES ====================
    
    __table_args__ = (
        Index('idx_reservation_status_needed', 'status', 'needed_by'),
        Index('idx_reservation_work_order', 'work_order_id'),
        Index('idx_reservation_crew', 'crew_id'),
        Index('idx_reservation_item', 'item_id'),
        Index('idx_reservation_priority', 'priority', 'is_critical'),
        CheckConstraint('quantity > 0', name='check_positive_quantity'),
        CheckConstraint('needed_by >= reserved_at', name='check_needed_after_reserved'),
        {'comment': 'Resource reservations managed by Supply agent'}
    )
    
    # ==================== METHODS ====================
    
    def __init__(self, **kwargs):
        """Initialize reservation with auto-generated reservation number."""
        super().__init__(**kwargs)
        if not self.reservation_number:
            self.reservation_number = self.generate_reservation_number()
        
        # Set expiry time (default 24 hours if not specified)
        if not self.expiry_time and self.needed_by:
            self.expiry_time = self.needed_by + timedelta(hours=24)
    
    @staticmethod
    def generate_reservation_number() -> str:
        """
        Generate human-readable reservation number.
        Format: RES-YYYY-MMDD-NNN
        
        Returns:
            str: Formatted reservation number
        """
        now = datetime.utcnow()
        date_str = now.strftime('%Y-%m%d')
        
        # Count reservations today
        today_start = datetime(now.year, now.month, now.day)
        count = Reservation.query.filter(
            Reservation.created_at >= today_start
        ).count()
        
        return f"RES-{date_str}-{count + 1:03d}"
    
    def allocate_to_crew(self, crew_id: uuid.UUID, assigned_by: str = 'scheduler'):
        """
        Allocate reservation to crew (called by Scheduler).
        
        Args:
            crew_id: UUID of crew receiving resource
            assigned_by: Agent making the assignment
        """
        self.crew_id = crew_id
        self.assigned_by = assigned_by
        self.status = ReservationStatus.ALLOCATED
        self.allocated_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def mark_picked_up(self, pickup_time: datetime = None):
        """
        Mark resource as picked up by crew.
        
        Args:
            pickup_time: Time of pickup (defaults to now)
        """
        self.actual_pickup_time = pickup_time or datetime.utcnow()
        self.status = ReservationStatus.IN_USE
        self.updated_at = datetime.utcnow()
    
    def mark_returned(self, condition: str = 'good', notes: str = None):
        """
        Mark resource as returned to inventory.
        
        Args:
            condition: Condition on return (good, damaged, needs_maintenance)
            notes: Usage notes from crew
        """
        self.actual_return_time = datetime.utcnow()
        self.status = ReservationStatus.RETURNED
        self.condition_on_return = condition
        self.usage_notes = notes
        self.updated_at = datetime.utcnow()
        
        # Calculate actual usage duration
        if self.actual_pickup_time:
            duration = (self.actual_return_time - self.actual_pickup_time).total_seconds() / 3600
            self.actual_duration_hours = round(duration, 2)
        
        # Calculate rental cost if applicable
        if self.procurement_method == ProcurementMethod.RENTAL and self.rental_rate:
            if self.actual_duration_hours:
                days = max(1, int(self.actual_duration_hours / 24) + 1)
                self.rental_duration_days = days
                self.rental_total_cost = self.rental_rate * days
    
    def transfer_to_crew(self, to_crew_id: uuid.UUID, to_work_order_id: uuid.UUID, reason: str):
        """
        Transfer resource directly to another crew (cross-loading).
        
        Args:
            to_crew_id: UUID of receiving crew
            to_work_order_id: UUID of receiving work order
            reason: Reason for transfer
        """
        self.transferred_to_crew_id = to_crew_id
        self.transferred_to_work_order_id = to_work_order_id
        self.transfer_reason = reason
        self.status = ReservationStatus.TRANSFERRED
        self.updated_at = datetime.utcnow()
    
    def mark_expired(self):
        """Mark reservation as expired (not picked up in time)."""
        self.status = ReservationStatus.EXPIRED
        self.updated_at = datetime.utcnow()
    
    def cancel(self, reason: str = None):
        """
        Cancel reservation.
        
        Args:
            reason: Cancellation reason
        """
        self.status = ReservationStatus.CANCELLED
        self.notes = f"Cancelled: {reason}" if reason else "Cancelled"
        self.updated_at = datetime.utcnow()
    
    def check_expiry(self) -> bool:
        """
        Check if reservation has expired.
        
        Returns:
            bool: True if expired
        """
        if self.expiry_time and datetime.utcnow() > self.expiry_time:
            if self.status in [ReservationStatus.PENDING, ReservationStatus.RESERVED]:
                self.mark_expired()
                return True
        return False
    
    def calculate_time_until_needed(self) -> int:
        """
        Calculate minutes until resource is needed.
        
        Returns:
            int: Minutes until needed_by time (negative if overdue)
        """
        if self.needed_by:
            delta = self.needed_by - datetime.utcnow()
            return int(delta.total_seconds() / 60)
        return 0
    
    def is_overdue(self) -> bool:
        """
        Check if resource is overdue for return.
        
        Returns:
            bool: True if resource should have been returned
        """
        if self.status == ReservationStatus.IN_USE and self.required_until:
            return datetime.utcnow() > self.required_until
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert reservation to dictionary for JSON serialization.
        
        Returns:
            dict: Reservation data
        """
        return {
            'id': str(self.id),
            'reservation_number': self.reservation_number,
            'resource_type': self.resource_type.value if self.resource_type else None,
            'item_id': self.item_id,
            'item_name': self.item_name,
            'quantity': self.quantity,
            'unit': self.unit,
            'work_order_id': str(self.work_order_id),
            'crew_id': str(self.crew_id) if self.crew_id else None,
            'status': self.status.value if self.status else None,
            'priority': self.priority.value if self.priority else None,
            'is_critical': self.is_critical,
            'reserved_at': self.reserved_at.isoformat() if self.reserved_at else None,
            'needed_by': self.needed_by.isoformat() if self.needed_by else None,
            'required_until': self.required_until.isoformat() if self.required_until else None,
            'pickup_location': self.pickup_location,
            'procurement_method': self.procurement_method.value if self.procurement_method else None,
            'total_cost': self.total_cost,
            'fema_eligible': self.fema_eligible,
            'has_conflict': self.has_conflict,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def __repr__(self) -> str:
        """String representation of reservation."""
        return (
            f"<Reservation {self.reservation_number} "
            f"item={self.item_name} "
            f"qty={self.quantity} "
            f"status={self.status.value if self.status else 'N/A'}>"
        )


# Export model and enums
__all__ = [
    'Reservation',
    'ResourceType',
    'ReservationStatus',
    'PriorityLevel',
    'ProcurementMethod'
]
