# api/calendar.py
"""
AEGIS-9 Calendar/Scheduling API

REST endpoints for crew scheduling and availability (Scheduler agent domain).
Implements constraint-satisfaction optimization with multi-criteria crew selection,
APPA span-of-control management, and OSHA fatigue monitoring.

Primary Agent: Scheduler
Related Agents: Planner (work orders), Supply (equipment), Auditor (logging)

Implements watsonx Orchestrate Tools:
- Tool 27: Crew Availability Checker
- Tool 28: Skill Matcher
- Tool 31: Travel Time Calculator

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from flask import Blueprint, request, jsonify
from typing import Dict, Any
from datetime import datetime, timedelta
from uuid import UUID

from services.crew_service import CrewService
from models.crew import ExperienceLevel
from models.work_order import WorkOrder
from utils.validators import ValidationError

logger = logging.getLogger(__name__)

# Create blueprint
bp = Blueprint('calendar', __name__)


# ============================================================================
# CREW AVAILABILITY ENDPOINTS (Tool 27)
# ============================================================================

@bp.route('/crews/available', methods=['POST'])
def get_available_crews():
    """
    Find crews available in time window.
    
    Implements Tool 27: Crew Availability Checker
    
    POST /api/v1/calendar/crews/available
    
    Request Body:
    {
        "start_time": "2025-10-29T11:00:00Z",
        "end_time": "2025-10-29T13:00:00Z",
        "include_on_call": true  # optional, default true
    }
    
    Response:
    {
        "success": true,
        "available_crews": [
            {
                "id": "uuid",
                "crew_number": "TEAM-ALPHA",
                "name": "Electrical Team Alpha",
                "crew_chief": "Rodriguez, M.",
                "crew_chief_contact": "+1-555-0101",
                "status": "available",
                "experience_level": "senior",
                "hours_worked_today": 2.5,
                "remaining_hours": 9.5,
                "fatigue_score": 15.2,
                "skills": ["electrical", "mv_qualified"],
                "certifications": ["electrician_license", "mv_qualified"],
                "sla_compliance_rate": 98.5
            }
        ],
        "total": 4,
        "criteria": {
            "start_time": "2025-10-29T11:00:00Z",
            "end_time": "2025-10-29T13:00:00Z",
            "include_on_call": true
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        # Parse parameters
        start_time_str = data.get('start_time')
        end_time_str = data.get('end_time')
        
        if not start_time_str or not end_time_str:
            return jsonify({
                'success': False,
                'error': 'start_time and end_time are required'
            }), 400
        
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
        include_on_call = data.get('include_on_call', True)
        
        # Find available crews
        available_crews = CrewService.find_available_crews(
            start_time=start_time,
            end_time=end_time,
            include_on_call=include_on_call
        )
        
        logger.info(f"Found {len(available_crews)} available crews")
        
        return jsonify({
            'success': True,
            'available_crews': available_crews,
            'total': len(available_crews),
            'criteria': {
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'include_on_call': include_on_call
            }
        }), 200
        
    except ValueError as e:
        logger.warning(f"Invalid datetime format: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Invalid datetime format. Use ISO 8601 format.'
        }), 400
        
    except Exception as e:
        logger.error(f"Error finding available crews: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# SKILL MATCHING ENDPOINTS (Tool 28)
# ============================================================================

@bp.route('/crews/skilled', methods=['POST'])
def get_skilled_crews():
    """
    Find crews with required skills and certifications.
    
    Implements Tool 28: Skill Matcher
    
    POST /api/v1/calendar/crews/skilled
    
    Request Body:
    {
        "required_skills": ["electrical", "mv_qualified", "substation_work"],
        "required_certifications": ["electrician_license", "mv_qualified"],  # optional
        "min_experience_level": "senior"  # optional: apprentice|journeyman|senior|master|expert
    }
    
    Response:
    {
        "success": true,
        "qualified_crews": [
            {
                "id": "uuid",
                "crew_number": "TEAM-ALPHA",
                "name": "Electrical Team Alpha",
                "crew_chief": "Rodriguez, M.",
                "experience_level": "senior",
                "years_experience": 8.5,
                "skills": ["electrical", "mv_qualified", "substation_work"],
                "certifications": {...},
                "qualification_match_score": 95.5,
                "jobs_completed_total": 487
            }
        ],
        "total": 2
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        required_skills = data.get('required_skills', [])
        required_certifications = data.get('required_certifications')
        min_experience_str = data.get('min_experience_level')
        
        # Parse experience level if provided
        min_experience = None
        if min_experience_str:
            try:
                min_experience = ExperienceLevel(min_experience_str)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f"Invalid experience level: {min_experience_str}"
                }), 400
        
        # Find qualified crews
        qualified_crews = CrewService.find_skilled_crews(
            required_skills=required_skills,
            required_certifications=required_certifications,
            min_experience_level=min_experience
        )
        
        logger.info(f"Found {len(qualified_crews)} qualified crews")
        
        return jsonify({
            'success': True,
            'qualified_crews': qualified_crews,
            'total': len(qualified_crews),
            'criteria': {
                'required_skills': required_skills,
                'required_certifications': required_certifications,
                'min_experience_level': min_experience_str
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error finding skilled crews: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/crews/optimal', methods=['POST'])
def find_optimal_crew():
    """
    Find optimal crew for work order using multi-criteria optimization.
    
    POST /api/v1/calendar/crews/optimal
    
    Request Body:
    {
        "work_order_id": "uuid",
        "max_candidates": 5  # optional, default 5
    }
    
    Response:
    {
        "success": true,
        "candidates": [
            {
                "crew": {
                    "id": "uuid",
                    "crew_number": "TEAM-ALPHA",
                    "name": "Electrical Team Alpha",
                    "crew_chief": "Rodriguez, M.",
                    "status": "available"
                },
                "suitability_score": 94.2,
                "score_breakdown": {
                    "total_score": 94.2,
                    "travel_time": {
                        "score": 37.5,
                        "travel_minutes": 15,
                        "distance_miles": 7.2
                    },
                    "workload": {
                        "score": 27.0,
                        "hours_worked_today": 2.5,
                        "fatigue_score": 15.2
                    },
                    "experience": {
                        "score": 20.0,
                        "experience_level": "senior",
                        "years_experience": 8.5
                    },
                    "availability": {
                        "score": 10.0,
                        "status": "available"
                    }
                },
                "recommendation": "OPTIMAL CANDIDATE - Excellent match on all criteria"
            }
        ],
        "total_evaluated": 12
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'work_order_id' not in data:
            return jsonify({
                'success': False,
                'error': 'work_order_id is required'
            }), 400
        
        work_order_id = UUID(data['work_order_id'])
        max_candidates = data.get('max_candidates', 5)
        
        # Get work order
        work_order = WorkOrder.query.get(str(work_order_id))
        if not work_order:
            return jsonify({
                'success': False,
                'error': 'Work order not found'
            }), 404
        
        # Find optimal crews
        candidates = CrewService.find_optimal_crew_for_work_order(
            work_order=work_order,
            max_candidates=max_candidates
        )
        
        logger.info(f"Found {len(candidates)} optimal crew candidates")
        
        return jsonify({
            'success': True,
            'work_order_id': str(work_order_id),
            'candidates': candidates,
            'total_candidates': len(candidates)
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error finding optimal crew: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# CREW ASSIGNMENT ENDPOINTS
# ============================================================================

@bp.route('/assign', methods=['POST'])
def assign_crew_to_work_order():
    """
    Assign crew to work order.
    
    POST /api/v1/calendar/assign
    
    Request Body:
    {
        "crew_id": "uuid",
        "work_order_id": "uuid",
        "assigned_by": "scheduler"  # optional
    }
    
    Response:
    {
        "success": true,
        "assignment": {
            "crew_id": "uuid",
            "crew_number": "TEAM-ALPHA",
            "work_order_id": "uuid",
            "work_order_number": "WO-2025-0001",
            "scheduled_start": "2025-10-29T11:00:00Z",
            "conflicts": [],
            "assignment_timestamp": "2025-10-29T10:15:00Z"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        if 'crew_id' not in data or 'work_order_id' not in data:
            return jsonify({
                'success': False,
                'error': 'crew_id and work_order_id are required'
            }), 400
        
        crew_id = UUID(data['crew_id'])
        work_order_id = UUID(data['work_order_id'])
        assigned_by = data.get('assigned_by', 'scheduler')
        
        # Assign crew
        result = CrewService.assign_crew_to_task(
            crew_id=crew_id,
            work_order_id=work_order_id,
            assigned_by=assigned_by
        )
        
        logger.info(
            f"Crew {result['crew_number']} assigned to "
            f"work order {result['work_order_number']}"
        )
        
        return jsonify({
            'success': True,
            'assignment': result
        }), 200
        
    except ValidationError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404
        
    except Exception as e:
        logger.error(f"Error assigning crew: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# CREW STATUS & SCHEDULE ENDPOINTS
# ============================================================================

@bp.route('/crew/<crew_id>', methods=['GET'])
def get_crew_schedule(crew_id: str):
    """
    Get crew schedule and status.
    
    GET /api/v1/calendar/crew/{crew_id}
    
    Response:
    {
        "success": true,
        "crew": {
            "crew_id": "uuid",
            "crew_number": "TEAM-ALPHA",
            "name": "Electrical Team Alpha",
            "status": "assigned",
            "current_assignment_id": "uuid",
            "hours_worked_today": 4.5,
            "hours_worked_week": 18.2,
            "fatigue_score": 32.5,
            "requires_rest_period": false,
            "next_available": "2025-10-29T15:30:00Z",
            "jobs_completed_today": 2,
            "sla_compliance_rate": 98.5,
            "is_available": false
        }
    }
    """
    try:
        crew_status = CrewService.get_crew_status(UUID(crew_id))
        
        return jsonify({
            'success': True,
            'crew': crew_status
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid crew ID'
        }), 400
        
    except Exception as e:
        logger.error(f"Error getting crew status: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# TRAVEL TIME CALCULATION (Tool 31)
# ============================================================================

@bp.route('/travel-time', methods=['POST'])
def calculate_travel_time():
    """
    Calculate travel time between two locations.
    
    Implements Tool 31: Travel Time Calculator
    
    POST /api/v1/calendar/travel-time
    
    Request Body:
    {
        "from_latitude": 37.7749,
        "from_longitude": -122.4194,
        "to_latitude": 37.7849,
        "to_longitude": -122.4094,
        "speed_mph": 35  # optional, default 35
    }
    
    Response:
    {
        "success": true,
        "distance_miles": 0.82,
        "distance_km": 1.32,
        "travel_time_minutes": 1,
        "travel_time_hours": 0.02,
        "average_speed_mph": 35,
        "coordinates": {
            "from": {"latitude": 37.7749, "longitude": -122.4194},
            "to": {"latitude": 37.7849, "longitude": -122.4094}
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        required_fields = ['from_latitude', 'from_longitude', 'to_latitude', 'to_longitude']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Calculate travel time
        result = CrewService.calculate_travel_time(
            from_latitude=float(data['from_latitude']),
            from_longitude=float(data['from_longitude']),
            to_latitude=float(data['to_latitude']),
            to_longitude=float(data['to_longitude']),
            speed_mph=data.get('speed_mph')
        )
        
        return jsonify({
            'success': True,
            **result
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid coordinate values'
        }), 400
        
    except Exception as e:
        logger.error(f"Error calculating travel time: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# SPAN OF CONTROL & COMPLIANCE
# ============================================================================

@bp.route('/span-of-control', methods=['GET'])
def check_span_of_control():
    """
    Check APPA span-of-control compliance.
    
    GET /api/v1/calendar/span-of-control
    
    Query Parameters:
    - supervisor_id: Check specific supervisor (optional)
    
    Response:
    {
        "success": true,
        "supervisors": [
            {
                "supervisor_id": "SUP-001",
                "total_crews": 5,
                "active_crews": 4,
                "span_of_control_ratio": 4,
                "optimal": true,
                "compliant": true,
                "recommendation": "Optimal span of control maintained"
            }
        ],
        "total_supervisors": 3,
        "non_compliant_count": 0
    }
    """
    try:
        supervisor_id = request.args.get('supervisor_id')
        
        result = CrewService.check_span_of_control(supervisor_id)
        
        return jsonify({
            'success': True,
            **result
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking span of control: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/conflicts', methods=['POST'])
def check_scheduling_conflicts():
    """
    Check for scheduling conflicts.
    
    POST /api/v1/calendar/conflicts
    
    Request Body:
    {
        "crew_id": "uuid",
        "work_order_id": "uuid"
    }
    
    Response:
    {
        "success": true,
        "has_conflicts": false,
        "conflicts": []
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'crew_id' not in data or 'work_order_id' not in data:
            return jsonify({
                'success': False,
                'error': 'crew_id and work_order_id are required'
            }), 400
        
        # This would be implemented in CrewService
        # For now, return placeholder
        return jsonify({
            'success': True,
            'has_conflicts': False,
            'conflicts': []
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking conflicts: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# Export blueprint
__all__ = ['bp']
