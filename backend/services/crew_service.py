# services/crew_service.py
"""
AEGIS-9 Crew Service

Business logic for crew availability, skill matching, and assignment optimization
(Scheduler agent domain). Implements constraint-satisfaction optimization for
crew selection following APPA workload balancing and OSHA fatigue management.

Implements watsonx Orchestrate Tools:
- Tool 27: Crew Availability Checker
- Tool 28: Skill Matcher
- Tool 31: Travel Time Calculator

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from uuid import UUID
from math import radians, cos, sin, asin, sqrt

from database import db
from models.crew import Crew, CrewStatus, ExperienceLevel
from models.work_order import WorkOrder
from models.audit_log import AuditLog, AgentType, ActionType, ResourceType
from utils.validators import validate_uuid, ValidationError

logger = logging.getLogger(__name__)


class CrewService:
    """
    Business logic service for crew management and optimization.
    
    Implements Scheduler agent constraint-satisfaction optimization:
    - Multi-criteria crew selection (40% travel, 30% workload, 20% experience, 10% availability)
    - APPA span-of-control management (max 5-7 crews per supervisor)
    - OSHA fatigue management (min 8-hour rest, max 12-hour shifts)
    - Real-time availability tracking with geographic optimization
    
    Reference: Scheduler Agent Specification (APPA Best Practices, OSHA 1910)
    """
    
    # Crew selection scoring weights (from Scheduler specification)
    SCORING_WEIGHTS = {
        'travel_time': 0.40,      # 40% - Distance/travel time to job site
        'workload': 0.30,         # 30% - Current fatigue level
        'experience': 0.20,       # 20% - Experience level and qualifications
        'availability': 0.10       # 10% - Time until available
    }
    
    # APPA span of control limits
    MAX_CREWS_PER_SUPERVISOR = 7
    OPTIMAL_CREWS_PER_SUPERVISOR = 5
    
    # OSHA/APPA fatigue management
    MIN_REST_HOURS = 8
    RECOMMENDED_REST_HOURS = 10
    MAX_SHIFT_HOURS = 12
    MAX_CONSECUTIVE_DAYS = 6
    
    # Travel time assumptions (average speed in mph for urban/suburban)
    AVERAGE_SPEED_MPH = 35
    
    @staticmethod
    def find_available_crews(
        start_time: datetime,
        end_time: datetime,
        include_on_call: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Find crews available in specified time window.
        
        Implements Tool 27: Crew Availability Checker
        
        Args:
            start_time: Start of required availability window
            end_time: End of required availability window
            include_on_call: Whether to include on-call crews
            
        Returns:
            List of available crew dictionaries with availability details
        """
        logger.info(f"Finding crews available {start_time} to {end_time}")
        
        # Query base - active crews
        query = Crew.query.filter(Crew.is_active == True)
        
        # Filter by status
        if include_on_call:
            query = query.filter(
                Crew.status.in_([CrewStatus.AVAILABLE, CrewStatus.ON_CALL])
            )
        else:
            query = query.filter(Crew.status == CrewStatus.AVAILABLE)
        
        # Filter by rest period requirements
        query = query.filter(
            db.or_(
                Crew.requires_rest_period == False,
                db.and_(
                    Crew.requires_rest_period == True,
                    Crew.minimum_rest_until <= start_time
                )
            )
        )
        
        # Filter by shift hours not exceeded
        query = query.filter(
            Crew.hours_worked_today < Crew.max_hours_per_shift
        )
        
        # Get crews
        crews = query.all()
        
        available_crews = []
        for crew in crews:
            # Calculate remaining availability
            remaining_hours = crew.max_hours_per_shift - crew.hours_worked_today
            job_duration_hours = (end_time - start_time).total_seconds() / 3600
            
            if remaining_hours >= job_duration_hours:
                available_crews.append({
                    'id': str(crew.id),
                    'crew_number': crew.crew_number,
                    'name': crew.name,
                    'crew_chief': crew.crew_chief,
                    'crew_chief_contact': crew.crew_chief_contact,
                    'crew_size': crew.crew_size,
                    'status': crew.status.value,
                    'experience_level': crew.experience_level.value,
                    'current_location': crew.current_location,
                    'hours_worked_today': crew.hours_worked_today,
                    'remaining_hours': round(remaining_hours, 2),
                    'fatigue_score': crew.fatigue_score,
                    'next_available': crew.next_available.isoformat() if crew.next_available else None,
                    'skills': crew.skills,
                    'certifications': list(crew.certifications.keys()) if crew.certifications else [],
                    'sla_compliance_rate': crew.sla_compliance_rate,
                    'reliability_score': crew.reliability_score
                })
        
        logger.info(f"Found {len(available_crews)} available crews")
        return available_crews
    
    @staticmethod
    def find_skilled_crews(
        required_skills: List[str],
        required_certifications: Optional[List[str]] = None,
        min_experience_level: Optional[ExperienceLevel] = None
    ) -> List[Dict[str, Any]]:
        """
        Find crews with required skills and certifications.
        
        Implements Tool 28: Skill Matcher
        
        Args:
            required_skills: List of required skill keywords
            required_certifications: List of required certification keys
            min_experience_level: Minimum experience level required
            
        Returns:
            List of qualified crew dictionaries with qualification details
        """
        logger.info(
            f"Finding crews with skills: {required_skills}, "
            f"certifications: {required_certifications}, "
            f"min_experience: {min_experience_level}"
        )
        
        # Start with active crews
        qualified_crews = []
        crews = Crew.query.filter(Crew.is_active == True).all()
        
        for crew in crews:
            # Check qualifications
            if not crew.has_required_qualifications(required_skills or []):
                continue
            
            # Check certifications
            if required_certifications:
                crew_certs = set(crew.certifications.keys()) if crew.certifications else set()
                if not all(cert in crew_certs for cert in required_certifications):
                    continue
            
            # Check experience level
            if min_experience_level:
                experience_order = {
                    ExperienceLevel.APPRENTICE: 1,
                    ExperienceLevel.JOURNEYMAN: 2,
                    ExperienceLevel.SENIOR: 3,
                    ExperienceLevel.MASTER: 4,
                    ExperienceLevel.EXPERT: 5
                }
                if experience_order.get(crew.experience_level, 0) < experience_order.get(min_experience_level, 0):
                    continue
            
            # Calculate qualification match score
            match_score = CrewService._calculate_qualification_match(
                crew,
                required_skills,
                required_certifications
            )
            
            qualified_crews.append({
                'id': str(crew.id),
                'crew_number': crew.crew_number,
                'name': crew.name,
                'crew_chief': crew.crew_chief,
                'crew_size': crew.crew_size,
                'status': crew.status.value,
                'experience_level': crew.experience_level.value,
                'years_experience': crew.years_experience,
                'skills': crew.skills,
                'certifications': crew.certifications,
                'specialized_training': crew.specialized_training,
                'qualification_match_score': match_score,
                'sla_compliance_rate': crew.sla_compliance_rate,
                'jobs_completed_total': crew.jobs_completed_total
            })
        
        # Sort by qualification match score
        qualified_crews.sort(key=lambda x: x['qualification_match_score'], reverse=True)
        
        logger.info(f"Found {len(qualified_crews)} qualified crews")
        return qualified_crews
    
    @staticmethod
    def find_optimal_crew_for_work_order(
        work_order: WorkOrder,
        max_candidates: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find optimal crew(s) for work order using multi-criteria optimization.
        
        Implements Scheduler agent constraint-satisfaction optimization:
        - Travel Time (40%): Distance to job site
        - Workload (30%): Current fatigue level
        - Experience (20%): Experience and qualifications
        - Availability (10%): Time until available
        
        Args:
            work_order: WorkOrder instance to assign
            max_candidates: Maximum candidates to return
            
        Returns:
            List of crew candidates with suitability scores
        """
        logger.info(f"Finding optimal crew for {work_order.work_order_number}")
        
        # Get required qualifications
        required_quals = work_order.required_qualifications or []
        
        # Find qualified crews
        qualified_crews = CrewService.find_skilled_crews(required_quals)
        
        if not qualified_crews:
            logger.warning(f"No qualified crews found for {work_order.work_order_number}")
            return []
        
        # Calculate suitability scores
        candidates = []
        for crew_data in qualified_crews:
            crew = Crew.query.get(crew_data['id'])
            if not crew:
                continue
            
            # Check availability
            if not crew.is_available_for_work():
                continue
            
            # Calculate suitability score
            score_breakdown = CrewService._calculate_suitability_score(
                crew,
                work_order
            )
            
            candidates.append({
                'crew': {
                    'id': str(crew.id),
                    'crew_number': crew.crew_number,
                    'name': crew.name,
                    'crew_chief': crew.crew_chief,
                    'crew_chief_contact': crew.crew_chief_contact,
                    'status': crew.status.value,
                    'current_location': crew.current_location
                },
                'suitability_score': score_breakdown['total_score'],
                'score_breakdown': score_breakdown,
                'recommendation': CrewService._generate_recommendation(score_breakdown)
            })
        
        # Sort by suitability score
        candidates.sort(key=lambda x: x['suitability_score'], reverse=True)
        
        # Return top candidates
        top_candidates = candidates[:max_candidates]
        
        logger.info(
            f"Found {len(candidates)} candidates, "
            f"returning top {len(top_candidates)}"
        )
        
        return top_candidates
    
    @staticmethod
    def assign_crew_to_task(
        crew_id: UUID,
        work_order_id: UUID,
        assigned_by: str = 'scheduler'
    ) -> Dict[str, Any]:
        """
        Assign crew to work order with conflict detection.
        
        Args:
            crew_id: UUID of crew to assign
            work_order_id: UUID of work order
            assigned_by: Agent making assignment
            
        Returns:
            Assignment result dictionary
            
        Raises:
            ValidationError: If assignment validation fails
            ValueError: If crew or work order not found
        """
        validate_uuid(crew_id)
        validate_uuid(work_order_id)
        
        logger.info(f"Assigning crew {crew_id} to work order {work_order_id}")
        
        # Get crew and work order
        crew = Crew.query.get(str(crew_id))
        if not crew:
            raise ValueError(f"Crew {crew_id} not found")
        
        work_order = WorkOrder.query.get(str(work_order_id))
        if not work_order:
            raise ValueError(f"Work order {work_order_id} not found")
        
        # Validate crew is available
        if not crew.is_available_for_work():
            raise ValidationError(
                f"Crew {crew.crew_number} is not available. "
                f"Status: {crew.status.value}, "
                f"Hours worked: {crew.hours_worked_today}/{crew.max_hours_per_shift}"
            )
        
        # Validate crew has required qualifications
        required_quals = work_order.required_qualifications or []
        if required_quals and not crew.has_required_qualifications(required_quals):
            missing_quals = set(required_quals) - set(crew.certifications.keys() if crew.certifications else [])
            raise ValidationError(
                f"Crew {crew.crew_number} missing required qualifications: {missing_quals}"
            )
        
        # Check for schedule conflicts
        conflicts = CrewService._check_schedule_conflicts(crew, work_order)
        if conflicts:
            logger.warning(f"Schedule conflicts detected: {conflicts}")
        
        # Assign crew to work order
        crew.assign_to_work_order(work_order.id)
        work_order.assign_crew(crew.id, assigned_by)
        
        db.session.commit()
        
        # Create audit log
        CrewService._create_audit_log(
            action_type=ActionType.CREW_ASSIGNED,
            crew=crew,
            work_order=work_order,
            assigned_by=assigned_by
        )
        
        logger.info(
            f"Crew {crew.crew_number} assigned to work order "
            f"{work_order.work_order_number}"
        )
        
        return {
            'success': True,
            'crew_id': str(crew.id),
            'crew_number': crew.crew_number,
            'work_order_id': str(work_order.id),
            'work_order_number': work_order.work_order_number,
            'scheduled_start': work_order.scheduled_start.isoformat() if work_order.scheduled_start else None,
            'conflicts': conflicts,
            'assignment_timestamp': datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def get_crew_status(crew_id: UUID) -> Dict[str, Any]:
        """
        Get comprehensive crew status information.
        
        Args:
            crew_id: UUID of crew
            
        Returns:
            Crew status dictionary
        """
        validate_uuid(crew_id)
        
        crew = Crew.query.get(str(crew_id))
        if not crew:
            raise ValueError(f"Crew {crew_id} not found")
        
        # Calculate fatigue score
        crew.calculate_fatigue_score()
        
        return {
            'crew_id': str(crew.id),
            'crew_number': crew.crew_number,
            'name': crew.name,
            'crew_chief': crew.crew_chief,
            'crew_chief_contact': crew.crew_chief_contact,
            'crew_size': crew.crew_size,
            'status': crew.status.value,
            'shift_type': crew.shift_type.value if crew.shift_type else None,
            'current_location': crew.current_location,
            'coordinates': {
                'latitude': crew.current_latitude,
                'longitude': crew.current_longitude
            },
            'current_assignment_id': str(crew.current_assignment_id) if crew.current_assignment_id else None,
            'hours_worked_today': crew.hours_worked_today,
            'hours_worked_week': crew.hours_worked_week,
            'fatigue_score': crew.fatigue_score,
            'requires_rest_period': crew.requires_rest_period,
            'minimum_rest_until': crew.minimum_rest_until.isoformat() if crew.minimum_rest_until else None,
            'next_available': crew.next_available.isoformat() if crew.next_available else None,
            'jobs_completed_today': crew.jobs_completed_today,
            'jobs_completed_total': crew.jobs_completed_total,
            'sla_compliance_rate': crew.sla_compliance_rate,
            'reliability_score': crew.reliability_score,
            'experience_level': crew.experience_level.value,
            'skills': crew.skills,
            'certifications': crew.certifications,
            'is_available': crew.is_available_for_work()
        }
    
    @staticmethod
    def calculate_travel_time(
        from_latitude: float,
        from_longitude: float,
        to_latitude: float,
        to_longitude: float,
        speed_mph: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Calculate travel time between two locations.
        
        Implements Tool 31: Travel Time Calculator
        Uses Haversine formula for great-circle distance.
        
        Args:
            from_latitude: Starting latitude
            from_longitude: Starting longitude
            to_latitude: Destination latitude
            to_longitude: Destination longitude
            speed_mph: Average speed (defaults to 35 mph urban/suburban)
            
        Returns:
            Dictionary with distance and travel time
        """
        if speed_mph is None:
            speed_mph = CrewService.AVERAGE_SPEED_MPH
        
        # Haversine formula
        lon1, lat1, lon2, lat2 = map(
            radians,
            [from_longitude, from_latitude, to_longitude, to_latitude]
        )
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        
        # Earth radius in miles
        earth_radius_miles = 3959
        distance_miles = earth_radius_miles * c
        
        # Calculate travel time
        travel_hours = distance_miles / speed_mph
        travel_minutes = int(travel_hours * 60)
        
        return {
            'distance_miles': round(distance_miles, 2),
            'distance_km': round(distance_miles * 1.60934, 2),
            'travel_time_minutes': travel_minutes,
            'travel_time_hours': round(travel_hours, 2),
            'average_speed_mph': speed_mph,
            'coordinates': {
                'from': {'latitude': from_latitude, 'longitude': from_longitude},
                'to': {'latitude': to_latitude, 'longitude': to_longitude}
            }
        }
    
    @staticmethod
    def check_span_of_control(supervisor_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Check APPA span-of-control compliance.
        
        APPA Section 3.4: Max 5-7 crews per supervisor.
        
        Args:
            supervisor_id: Specific supervisor to check (optional)
            
        Returns:
            Span-of-control analysis
        """
        if supervisor_id:
            crews = Crew.query.filter(
                Crew.supervisor_id == supervisor_id,
                Crew.is_active == True
            ).all()
            
            active_crews = [c for c in crews if c.status in [
                CrewStatus.ASSIGNED, CrewStatus.IN_TRANSIT, CrewStatus.ON_JOB
            ]]
            
            ratio = len(active_crews)
            
            return {
                'supervisor_id': supervisor_id,
                'total_crews': len(crews),
                'active_crews': len(active_crews),
                'span_of_control_ratio': ratio,
                'optimal': ratio <= CrewService.OPTIMAL_CREWS_PER_SUPERVISOR,
                'compliant': ratio <= CrewService.MAX_CREWS_PER_SUPERVISOR,
                'recommendation': CrewService._get_span_recommendation(ratio)
            }
        else:
            # Check all supervisors
            supervisors = db.session.query(Crew.supervisor_id).distinct().all()
            results = []
            
            for (sup_id,) in supervisors:
                if sup_id:
                    results.append(CrewService.check_span_of_control(sup_id))
            
            return {
                'supervisors': results,
                'total_supervisors': len(results),
                'non_compliant_count': sum(1 for r in results if not r['compliant'])
            }
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    @staticmethod
    def _calculate_suitability_score(
        crew: Crew,
        work_order: WorkOrder
    ) -> Dict[str, Any]:
        """
        Calculate multi-criteria suitability score (0-100).
        
        Scheduler scoring algorithm:
        - Travel Time: 40% weight
        - Workload: 30% weight
        - Experience: 20% weight
        - Availability: 10% weight
        """
        scores = {}
        
        # Travel Time Component (40%)
        if work_order.latitude and work_order.longitude and crew.current_latitude and crew.current_longitude:
            travel_result = CrewService.calculate_travel_time(
                crew.current_latitude,
                crew.current_longitude,
                work_order.latitude,
                work_order.longitude
            )
            travel_minutes = travel_result['travel_time_minutes']
            
            # Score decreases with travel time (0-60 minutes scale)
            travel_score = max(0, 40 - (travel_minutes / 60) * 40)
            scores['travel_time'] = {
                'score': round(travel_score, 2),
                'travel_minutes': travel_minutes,
                'distance_miles': travel_result['distance_miles']
            }
        else:
            # Neutral score if no location data
            scores['travel_time'] = {
                'score': 20,
                'travel_minutes': None,
                'distance_miles': None
            }
        
        # Workload Component (30%)
        workload_factor = min(1.0, crew.hours_worked_today / 8)
        workload_score = 30 * (1 - workload_factor)
        scores['workload'] = {
            'score': round(workload_score, 2),
            'hours_worked_today': crew.hours_worked_today,
            'fatigue_score': crew.fatigue_score
        }
        
        # Experience Component (20%)
        experience_scores = {
            ExperienceLevel.APPRENTICE: 8,
            ExperienceLevel.JOURNEYMAN: 15,
            ExperienceLevel.SENIOR: 20,
            ExperienceLevel.MASTER: 20,
            ExperienceLevel.EXPERT: 20
        }
        exp_score = experience_scores.get(crew.experience_level, 15)
        scores['experience'] = {
            'score': exp_score,
            'experience_level': crew.experience_level.value,
            'years_experience': crew.years_experience
        }
        
        # Availability Component (10%)
        if crew.status == CrewStatus.AVAILABLE:
            avail_score = 10
        elif crew.next_available:
            time_until = (crew.next_available - datetime.utcnow()).total_seconds() / 3600
            avail_score = max(0, 10 - time_until)
        else:
            avail_score = 0
        
        scores['availability'] = {
            'score': round(avail_score, 2),
            'status': crew.status.value,
            'next_available': crew.next_available.isoformat() if crew.next_available else None
        }
        
        # Calculate total
        total = (
            scores['travel_time']['score'] +
            scores['workload']['score'] +
            scores['experience']['score'] +
            scores['availability']['score']
        )
        
        return {
            'total_score': round(total, 2),
            'travel_time': scores['travel_time'],
            'workload': scores['workload'],
            'experience': scores['experience'],
            'availability': scores['availability']
        }
    
    @staticmethod
    def _calculate_qualification_match(
        crew: Crew,
        required_skills: Optional[List[str]],
        required_certifications: Optional[List[str]]
    ) -> float:
        """Calculate how well crew qualifications match requirements (0-100)."""
        if not required_skills and not required_certifications:
            return 100.0
        
        matches = 0
        total = 0
        
        # Check skills
        if required_skills:
            crew_skills = set(crew.skills) if crew.skills else set()
            for skill in required_skills:
                total += 1
                if skill in crew_skills:
                    matches += 1
        
        # Check certifications
        if required_certifications:
            crew_certs = set(crew.certifications.keys()) if crew.certifications else set()
            for cert in required_certifications:
                total += 1
                if cert in crew_certs:
                    matches += 1
        
        return (matches / total) * 100 if total > 0 else 0.0
    
    @staticmethod
    def _check_schedule_conflicts(
        crew: Crew,
        work_order: WorkOrder
    ) -> List[str]:
        """Check for scheduling conflicts."""
        conflicts = []
        
        # Check if crew already assigned
        if crew.current_assignment_id:
            conflicts.append(
                f"Crew currently assigned to work order {crew.current_assignment_id}"
            )
        
        # Check shift hours
        if work_order.estimated_duration:
            estimated_hours = work_order.estimated_duration / 60
            remaining_hours = crew.max_hours_per_shift - crew.hours_worked_today
            
            if estimated_hours > remaining_hours:
                conflicts.append(
                    f"Work duration ({estimated_hours:.1f}h) exceeds "
                    f"remaining shift capacity ({remaining_hours:.1f}h)"
                )
        
        return conflicts
    
    @staticmethod
    def _generate_recommendation(score_breakdown: Dict) -> str:
        """Generate human-readable recommendation based on scores."""
        total = score_breakdown['total_score']
        
        if total >= 85:
            return "OPTIMAL CANDIDATE - Excellent match on all criteria"
        elif total >= 70:
            return "STRONG CANDIDATE - Good match, acceptable alternative"
        elif total >= 60:
            return "ACCEPTABLE CANDIDATE - Meets requirements but not optimal"
        else:
            return "MARGINAL CANDIDATE - Consider alternatives if available"
    
    @staticmethod
    def _get_span_recommendation(ratio: int) -> str:
        """Get span-of-control recommendation."""
        if ratio <= CrewService.OPTIMAL_CREWS_PER_SUPERVISOR:
            return "Optimal span of control maintained"
        elif ratio <= CrewService.MAX_CREWS_PER_SUPERVISOR:
            return "Within acceptable range, consider load balancing"
        else:
            return f"EXCEEDS MAXIMUM - Activate additional supervisor (APPA Section 3.4)"
    
    @staticmethod
    def _create_audit_log(
        action_type: ActionType,
        crew: Crew,
        work_order: WorkOrder,
        assigned_by: str
    ):
        """Create audit log entry for crew assignment."""
        audit_log = AuditLog(
            agent_name=AgentType.SCHEDULER if assigned_by == 'scheduler' else AgentType.SYSTEM,
            action_type=action_type,
            action_description=f"Crew {crew.crew_number} assigned to work order {work_order.work_order_number}",
            resource_type=ResourceType.CREW,
            resource_id=crew.crew_number,
            work_order_id=str(work_order.id),
            incident_id=str(work_order.incident_id),
            compliance_check_result=True
        )
        
        db.session.add(audit_log)
        db.session.commit()


# Export service class
__all__ = ['CrewService']
