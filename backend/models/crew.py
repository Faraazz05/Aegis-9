# models/crew.py
"""
AEGIS-9 Crew Model

Represents response teams and field crews that execute work orders.
The Scheduler agent uses this model to match qualified, available crews
to work orders based on skills, certifications, location, and workload.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime, 
    Boolean, JSON, Enum as SQLEnum, Index, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import db
import enum


# ==================== ENUMS ====================

class CrewStatus(str, enum.Enum):
    """
    Crew availability status for Scheduler matching.
    Reference: Scheduler Agent constraint-satisfaction optimization
    """
    AVAILABLE = "available"          # Ready for assignment
    ASSIGNED = "assigned"            # Assigned to work order, not yet started
    IN_TRANSIT = "in_transit"        # Traveling to work site
    ON_JOB = "on_job"                # Currently executing work order
    ON_BREAK = "on_break"            # Scheduled rest period
    OFF_DUTY = "off_duty"            # Not on shift
    ON_CALL = "on_call"              # Available for emergency callout
    UNAVAILABLE = "unavailable"      # Temporarily unavailable (training, sick, etc.)


class ExperienceLevel(str, enum.Enum):
    """
    Crew experience classification for Scheduler ranking.
    Reference: Scheduler Agent crew selection scoring (20% weight)
    """
    APPRENTICE = "apprentice"        # 0-2 years experience
    JOURNEYMAN = "journeyman"        # 2-5 years experience
    SENIOR = "senior"                # 5-10 years experience
    MASTER = "master"                # 10+ years experience
    EXPERT = "expert"                # 15+ years, specialized expertise


class ShiftType(str, enum.Enum):
    """Work shift classification."""
    DAY = "day"              # 06:00-18:00
    EVENING = "evening"      # 14:00-22:00
    NIGHT = "night"          # 22:00-06:00
    ROTATING = "rotating"    # Rotating shift schedule
    ON_CALL = "on_call"      # Emergency on-call


# ==================== CREW MODEL ====================

class Crew(db.Model):
    """
    Response team/crew model for Scheduler agent matching.
    
    The Scheduler uses constraint-satisfaction optimization to match crews
    to work orders based on qualifications, availability, location, safety
    regulations, and workload distribution (APPA span-of-control principles).
    """
    
    __tablename__ = 'crews'
    
    # ==================== PRIMARY FIELDS ====================
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique crew identifier (UUID)"
    )
    
    crew_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable crew ID (e.g., TEAM-ALPHA, CREW-001)"
    )
    
    name = Column(
        String(100),
        nullable=False,
        unique=True,
        comment="Crew name/designation"
    )
    
    # ==================== CREW COMPOSITION ====================
    
    crew_chief = Column(
        String(100),
        nullable=False,
        comment="Crew chief/supervisor name"
    )
    
    crew_chief_badge = Column(
        String(50),
        nullable=True,
        comment="Crew chief badge/employee number"
    )
    
    crew_chief_contact = Column(
        String(50),
        nullable=False,
        comment="Crew chief mobile phone"
    )
    
    crew_size = Column(
        Integer,
        nullable=False,
        default=1,
        comment="Total number of crew members"
    )
    
    crew_composition = Column(
        JSON,
        nullable=True,
        comment="Detailed crew member roster"
    )
    # Format: [
    #   {
    #     "name": "Rodriguez",
    #     "badge": "1305",
    #     "role": "electrician",
    #     "license": "EL-47829",
    #     "certifications": ["mv_qualified", "arc_flash"]
    #   },
    #   {
    #     "name": "Chen",
    #     "badge": "1422",
    #     "role": "lineworker",
    #     "certifications": ["mv_qualified", "confined_space"]
    #   }
    # ]
    
    # ==================== SKILLS & QUALIFICATIONS ====================
    
    skills = Column(
        JSON,
        nullable=False,
        comment="Primary skills/disciplines (Scheduler qualification matching)"
    )
    # Standard skills: electrical, mechanical, civil, hvac, plumbing,
    # safety, inspection, emergency_response, telecommunications,
    # water_treatment, hazmat, confined_space
    
    certifications = Column(
        JSON,
        nullable=False,
        comment="Active certifications with expiry dates"
    )
    # Format: {
    #   "electrician_license": {
    #     "number": "EL-47829",
    #     "issued": "2020-06-15",
    #     "expires": "2026-06-15",
    #     "issuing_authority": "State Board"
    #   },
    #   "mv_qualified": {
    #     "level": "Medium Voltage 35kV",
    #     "issued": "2021-03-10",
    #     "expires": "2026-03-10"
    #   },
    #   "osha_30": {
    #     "issued": "2022-01-20",
    #     "expires": null  # No expiry
    #   }
    # }
    
    specialized_training = Column(
        JSON,
        nullable=True,
        comment="Additional specialized training completed"
    )
    # Examples: confined_space, fall_protection, hot_work_permit,
    # hazmat_awareness, crane_operations, underground_cable
    
    experience_level = Column(
        SQLEnum(ExperienceLevel),
        nullable=False,
        default=ExperienceLevel.JOURNEYMAN,
        comment="Overall crew experience level (Scheduler 20% scoring weight)"
    )
    
    years_experience = Column(
        Float,
        nullable=True,
        comment="Average crew years of experience"
    )
    
    specialty_areas = Column(
        JSON,
        nullable=True,
        comment="Specialized expertise areas"
    )
    # Examples: transformer_maintenance, substation_work, underground_cable,
    # aerial_work, disaster_response, hazmat_cleanup
    
    # ==================== AVAILABILITY & SCHEDULING ====================
    
    status = Column(
        SQLEnum(CrewStatus),
        nullable=False,
        default=CrewStatus.OFF_DUTY,
        index=True,
        comment="Current availability status (Scheduler constraint)"
    )
    
    shift_type = Column(
        SQLEnum(ShiftType),
        nullable=False,
        default=ShiftType.DAY,
        comment="Current shift assignment"
    )
    
    shift_start = Column(
        DateTime,
        nullable=True,
        comment="Current shift start time"
    )
    
    shift_end = Column(
        DateTime,
        nullable=True,
        comment="Current shift end time"
    )
    
    availability_start = Column(
        DateTime,
        nullable=True,
        index=True,
        comment="When crew becomes available (after rest period/current job)"
    )
    
    availability_end = Column(
        DateTime,
        nullable=True,
        comment="When crew availability window ends"
    )
    
    next_available = Column(
        DateTime,
        nullable=True,
        index=True,
        comment="Next available time (Scheduler constraint satisfaction)"
    )
    
    # ==================== LOCATION & LOGISTICS ====================
    
    home_base = Column(
        String(255),
        nullable=False,
        comment="Home base location/depot"
    )
    
    current_location = Column(
        String(500),
        nullable=True,
        comment="Current location (for travel time calculation)"
    )
    
    current_latitude = Column(
        Float,
        nullable=True,
        comment="Current latitude for distance calculation"
    )
    
    current_longitude = Column(
        Float,
        nullable=True,
        comment="Current longitude for distance calculation"
    )
    
    assigned_region = Column(
        String(100),
        nullable=True,
        comment="Primary service region/territory"
    )
    
    service_area_radius = Column(
        Float,
        nullable=True,
        comment="Normal service area radius (miles/km)"
    )
    
    # ==================== WORKLOAD TRACKING ====================
    
    current_assignment_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        comment="Current work order assignment"
    )
    
    hours_worked_today = Column(
        Float,
        default=0.0,
        comment="Hours worked in current shift (Scheduler workload balancing)"
    )
    
    hours_worked_week = Column(
        Float,
        default=0.0,
        comment="Total hours worked this week"
    )
    
    jobs_completed_today = Column(
        Integer,
        default=0,
        comment="Number of jobs completed today"
    )
    
    jobs_completed_total = Column(
        Integer,
        default=0,
        comment="Total jobs completed (experience metric)"
    )
    
    last_job_end_time = Column(
        DateTime,
        nullable=True,
        comment="When last job was completed (for rest period calculation)"
    )
    
    last_rest_period_start = Column(
        DateTime,
        nullable=True,
        comment="When last rest period began"
    )
    
    last_rest_period_end = Column(
        DateTime,
        nullable=True,
        comment="When last rest period ended"
    )
    
    consecutive_days_worked = Column(
        Integer,
        default=0,
        comment="Consecutive days worked (fatigue tracking)"
    )
    
    # ==================== FATIGUE & SAFETY MANAGEMENT ====================
    # Reference: APPA Section 5.1 Rest Period Requirements
    # OSHA fatigue management: minimum 8-hour rest, recommended 10-12 hours
    
    fatigue_score = Column(
        Float,
        default=0.0,
        comment="Fatigue risk score 0-100, higher = more fatigued"
    )
    
    requires_rest_period = Column(
        Boolean,
        default=False,
        comment="Whether crew requires mandatory rest before next assignment"
    )
    
    minimum_rest_until = Column(
        DateTime,
        nullable=True,
        comment="Earliest time crew can be assigned (after mandatory rest)"
    )
    
    max_hours_per_shift = Column(
        Integer,
        default=12,
        comment="Maximum hours allowed per shift (safety regulation)"
    )
    
    max_consecutive_days = Column(
        Integer,
        default=6,
        comment="Maximum consecutive workdays before mandatory rest day"
    )
    
    # ==================== EQUIPMENT & RESOURCES ====================
    
    assigned_vehicle = Column(
        String(100),
        nullable=True,
        comment="Assigned service vehicle"
    )
    
    vehicle_location = Column(
        String(255),
        nullable=True,
        comment="Current vehicle location"
    )
    
    vehicle_equipment = Column(
        JSON,
        nullable=True,
        comment="Equipment permanently assigned to vehicle"
    )
    # Format: ["loto_kit_05", "basic_tools", "ppe_inventory"]
    
    portable_equipment = Column(
        JSON,
        nullable=True,
        comment="Equipment currently checked out to crew"
    )
    
    # ==================== PERFORMANCE METRICS ====================
    
    average_job_duration_ratio = Column(
        Float,
        default=1.0,
        comment="Actual duration / estimated duration (efficiency metric)"
    )
    
    sla_compliance_rate = Column(
        Float,
        default=100.0,
        comment="Percentage of jobs completed within SLA (0-100)"
    )
    
    safety_incident_count = Column(
        Integer,
        default=0,
        comment="Number of safety incidents (lower is better)"
    )
    
    quality_score = Column(
        Float,
        default=100.0,
        comment="Work quality score 0-100 (verification pass rate)"
    )
    
    reliability_score = Column(
        Float,
        default=100.0,
        comment="Reliability score 0-100 (on-time arrival, completion rate)"
    )
    
    customer_satisfaction = Column(
        Float,
        nullable=True,
        comment="Customer satisfaction rating 0-5 stars"
    )
    
    # ==================== COMMUNICATION ====================
    
    primary_contact = Column(
        String(50),
        nullable=False,
        comment="Primary phone number (usually crew chief mobile)"
    )
    
    radio_channel = Column(
        String(50),
        nullable=True,
        comment="Assigned radio channel/frequency"
    )
    
    radio_callsign = Column(
        String(50),
        nullable=True,
        comment="Radio callsign"
    )
    
    email = Column(
        String(255),
        nullable=True,
        comment="Email for crew chief or group"
    )
    
    preferred_contact_method = Column(
        String(50),
        default='mobile',
        comment="Preferred contact method (mobile, radio, email)"
    )
    
    # ==================== COORDINATION ====================
    
    supervisor_id = Column(
        String(100),
        nullable=True,
        comment="Supervising manager/coordinator"
    )
    
    span_of_control_count = Column(
        Integer,
        default=0,
        comment="Number of crews under same supervisor (APPA max 5-7)"
    )
    
    coordinating_crews = Column(
        JSON,
        nullable=True,
        comment="Other crews working on related jobs (coordination required)"
    )
    
    # ==================== CONSTRAINTS & RESTRICTIONS ====================
    
    work_restrictions = Column(
        JSON,
        nullable=True,
        comment="Work type restrictions or limitations"
    )
    # Examples: {"no_confined_space": "expired_certification",
    #            "no_heights_over_30ft": "medical_restriction"}
    
    environmental_restrictions = Column(
        JSON,
        nullable=True,
        comment="Environmental/weather restrictions"
    )
    # Examples: {"no_lightning_work": true, "min_temperature": 32}
    
    time_restrictions = Column(
        JSON,
        nullable=True,
        comment="Time-based work restrictions"
    )
    # Examples: {"noise_ordinance": "no_work_22:00-06:00_residential"}
    
    # ==================== METADATA ====================
    
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Crew record creation timestamp"
    )
    
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last update timestamp"
    )
    
    last_active = Column(
        DateTime,
        nullable=True,
        comment="Last activity timestamp"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Additional notes about crew"
    )
    
    tags = Column(
        JSON,
        nullable=True,
        comment="Tags for categorization"
    )
    
    is_active = Column(
        Boolean,
        default=True,
        comment="Whether crew is currently active in system"
    )
    
    is_mutual_aid = Column(
        Boolean,
        default=False,
        comment="Whether crew is from mutual aid/external organization"
    )
    
    mutual_aid_organization = Column(
        String(255),
        nullable=True,
        comment="External organization providing mutual aid"
    )
    
    # ==================== RELATIONSHIPS ====================
    
    work_orders = relationship(
        'WorkOrder',
        back_populates='crew',
        lazy='dynamic'
    )
    
    # ==================== INDEXES ====================
    
    __table_args__ = (
        Index('idx_crew_status_next_available', 'status', 'next_available'),
        Index('idx_crew_skills', 'skills'),  # GIN index for JSON in PostgreSQL
        Index('idx_crew_location', 'current_latitude', 'current_longitude'),
        Index('idx_crew_supervisor', 'supervisor_id'),
        CheckConstraint('hours_worked_today <= max_hours_per_shift', name='check_shift_hours'),
        CheckConstraint('crew_size > 0', name='check_crew_size'),
        {'comment': 'Crews managed by Scheduler agent for work order assignment'}
    )
    
    # ==================== METHODS ====================
    
    def calculate_suitability_score(self, work_order) -> float:
        """
        Calculate crew suitability score for work order (0-100).
        
        Scheduler Agent scoring algorithm:
        - Travel Time: 40% weight
        - Workload: 30% weight  
        - Experience: 20% weight
        - Availability: 10% weight
        
        Reference: Scheduler Agent Section 3.2 Crew Selection
        
        Args:
            work_order: WorkOrder instance to score against
            
        Returns:
            float: Suitability score 0-100
        """
        score = 0.0
        
        # Travel Time Component (40% weight)
        if work_order.latitude and work_order.longitude:
            travel_time = self.calculate_travel_time(
                work_order.latitude, 
                work_order.longitude
            )
            # Score decreases linearly with travel time (0-60 minutes)
            travel_score = max(0, 40 - (travel_time / 60) * 40)
            score += travel_score
        else:
            score += 20  # Neutral score if no location data
        
        # Workload Component (30% weight)
        # Prefer less fatigued crews
        workload_factor = min(1.0, self.hours_worked_today / 8)
        workload_score = 30 * (1 - workload_factor)
        score += workload_score
        
        # Experience Component (20% weight)
        experience_scores = {
            ExperienceLevel.APPRENTICE: 8,
            ExperienceLevel.JOURNEYMAN: 15,
            ExperienceLevel.SENIOR: 20,
            ExperienceLevel.MASTER: 20,
            ExperienceLevel.EXPERT: 20
        }
        score += experience_scores.get(self.experience_level, 15)
        
        # Availability Component (10% weight)
        if self.status == CrewStatus.AVAILABLE:
            score += 10
        elif self.next_available:
            time_until = (self.next_available - datetime.utcnow()).total_seconds() / 3600
            # Score decreases if crew not available soon
            availability_score = max(0, 10 - time_until)
            score += availability_score
        
        return round(score, 2)
    
    def calculate_travel_time(self, dest_lat: float, dest_lon: float) -> int:
        """
        Calculate travel time to destination in minutes.
        
        Uses Haversine formula for distance, assumes average speed 35 mph.
        
        Args:
            dest_lat: Destination latitude
            dest_lon: Destination longitude
            
        Returns:
            int: Estimated travel time in minutes
        """
        if not self.current_latitude or not self.current_longitude:
            return 30  # Default estimate if no location data
        
        from math import radians, cos, sin, asin, sqrt
        
        # Haversine formula
        lon1, lat1, lon2, lat2 = map(
            radians, 
            [self.current_longitude, self.current_latitude, dest_lon, dest_lat]
        )
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        miles = 3959 * c  # Earth radius in miles
        
        # Assume average speed 35 mph (urban/suburban)
        travel_hours = miles / 35
        return int(travel_hours * 60)
    
    def has_required_qualifications(self, required_qualifications: List[str]) -> bool:
        """
        Check if crew has all required qualifications.
        
        Args:
            required_qualifications: List of required qualification keys
            
        Returns:
            bool: True if crew has all qualifications
        """
        if not required_qualifications:
            return True
        
        crew_certs = set(self.certifications.keys()) if self.certifications else set()
        crew_skills = set(self.skills) if self.skills else set()
        crew_training = set(self.specialized_training) if self.specialized_training else set()
        
        crew_all_quals = crew_certs | crew_skills | crew_training
        
        return all(qual in crew_all_quals for qual in required_qualifications)
    
    def is_available_for_work(self) -> bool:
        """
        Check if crew is available for new assignment.
        
        Checks:
        - Status is AVAILABLE or ON_CALL
        - Not exceeded max hours per shift
        - Completed required rest period
        
        Returns:
            bool: True if available
        """
        # Check status
        if self.status not in [CrewStatus.AVAILABLE, CrewStatus.ON_CALL]:
            return False
        
        # Check shift hours
        if self.hours_worked_today >= self.max_hours_per_shift:
            return False
        
        # Check rest period requirement
        if self.requires_rest_period:
            if not self.minimum_rest_until:
                return False
            if datetime.utcnow() < self.minimum_rest_until:
                return False
        
        return True
    
    def calculate_fatigue_score(self) -> float:
        """
        Calculate crew fatigue risk score (0-100).
        
        APPA/OSHA fatigue management guidelines:
        - Hours worked today
        - Consecutive days worked
        - Time since last rest
        
        Returns:
            float: Fatigue score (higher = more fatigued)
        """
        score = 0.0
        
        # Hours worked today (0-50 points)
        if self.hours_worked_today >= 12:
            score += 50
        else:
            score += (self.hours_worked_today / 12) * 50
        
        # Consecutive days worked (0-30 points)
        if self.consecutive_days_worked >= 6:
            score += 30
        else:
            score += (self.consecutive_days_worked / 6) * 30
        
        # Time since last rest (0-20 points)
        if self.last_rest_period_end:
            hours_since_rest = (datetime.utcnow() - self.last_rest_period_end).total_seconds() / 3600
            if hours_since_rest >= 12:
                score += 20
            else:
                score += (hours_since_rest / 12) * 20
        
        self.fatigue_score = round(score, 2)
        return self.fatigue_score
    
    def enforce_rest_period(self):
        """
        Enforce APPA/OSHA rest period requirements.
        
        APPA Section 5.1: Minimum 8 hours off-duty, preferably 10-12 hours
        """
        if self.hours_worked_today >= 12:
            self.requires_rest_period = True
            rest_hours = 10  # Recommended rest period
            self.minimum_rest_until = datetime.utcnow() + timedelta(hours=rest_hours)
            self.status = CrewStatus.OFF_DUTY
    
    def assign_to_work_order(self, work_order_id: uuid.UUID):
        """
        Assign crew to work order.
        
        Args:
            work_order_id: UUID of work order being assigned
        """
        self.current_assignment_id = work_order_id
        self.status = CrewStatus.ASSIGNED
        self.last_active = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def start_job(self):
        """Mark crew as actively working on job."""
        self.status = CrewStatus.ON_JOB
        self.last_active = datetime.utcnow()
    
    def complete_job(self, actual_duration: int):
        """
        Mark job as completed and update metrics.
        
        Args:
            actual_duration: Actual job duration in minutes
        """
        self.status = CrewStatus.AVAILABLE
        self.current_assignment_id = None
        self.hours_worked_today += actual_duration / 60
        self.hours_worked_week += actual_duration / 60
        self.jobs_completed_today += 1
        self.jobs_completed_total += 1
        self.last_job_end_time = datetime.utcnow()
        self.last_active = datetime.utcnow()
        
        # Check if rest period required
        self.calculate_fatigue_score()
        self.enforce_rest_period()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert crew to dictionary for JSON serialization.
        
        Returns:
            dict: Crew data
        """
        return {
            'id': str(self.id),
            'crew_number': self.crew_number,
            'name': self.name,
            'crew_chief': self.crew_chief,
            'crew_chief_contact': self.crew_chief_contact,
            'crew_size': self.crew_size,
            'skills': self.skills,
            'certifications': self.certifications,
            'experience_level': self.experience_level.value if self.experience_level else None,
            'status': self.status.value if self.status else None,
            'current_location': self.current_location,
            'hours_worked_today': self.hours_worked_today,
            'jobs_completed_today': self.jobs_completed_today,
            'fatigue_score': self.fatigue_score,
            'next_available': self.next_available.isoformat() if self.next_available else None,
            'primary_contact': self.primary_contact,
            'sla_compliance_rate': self.sla_compliance_rate,
            'reliability_score': self.reliability_score,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def __repr__(self) -> str:
        """String representation of crew."""
        return (
            f"<Crew {self.crew_number} '{self.name}' "
            f"status={self.status.value if self.status else 'N/A'} "
            f"experience={self.experience_level.value if self.experience_level else 'N/A'}>"
        )


# Export model and enums
__all__ = [
    'Crew',
    'CrewStatus',
    'ExperienceLevel',
    'ShiftType'
]
