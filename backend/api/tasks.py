# api/tasks.py
"""
AEGIS-9 Tasks API

REST endpoints for work order management (Planner agent domain).
Provides CRUD operations for work orders with SOP integration,
resource tracking, and safety protocol management.

Primary Agent: Planner
Related Agents: Scheduler (crew assignment), Supply (resources), Auditor (logging)

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from flask import Blueprint, request, jsonify
from typing import Dict, Any
from datetime import datetime
from uuid import UUID

from services.task_service import TaskService
from models.work_order import WorkOrderStatus, WorkOrderPriority
from utils.validators import ValidationError

logger = logging.getLogger(__name__)

# Create blueprint
bp = Blueprint('tasks', __name__)


# ============================================================================
# WORK ORDER MANAGEMENT ENDPOINTS
# ============================================================================

@bp.route('/', methods=['POST'])
def create_work_order():
    """
    Create new work order from incident.
    
    POST /api/v1/tasks
    
    Request Body:
    {
        "incident_id": "uuid",
        "title": "Work order title",
        "description": "Detailed description",
        "template": "emergency|repair|inspection|maintenance",  # optional
        "estimated_duration": 120,  # minutes, optional
        "priority": "immediate|high|medium|low",  # optional, inferred from incident
        "location": "Site location",
        "latitude": 37.7749,  # optional
        "longitude": -122.4194,  # optional
        "required_qualifications": ["electrician", "mv_qualified"],  # optional
        "hazards_identified": ["electrical", "heights"],  # optional
        "steps": [  # optional, auto-generated from template if not provided
            {
                "step_number": 1,
                "action": "Conduct safety briefing",
                "duration": 15,
                "sop_citation": "Per OSHA 1910.269"
            }
        ]
    }
    
    Response:
    {
        "success": true,
        "work_order": {
            "id": "uuid",
            "work_order_number": "WO-2025-0001",
            "status": "approved",
            "priority": "immediate",
            ...
        },
        "warnings": []  # Optional warnings about SOP coverage, resources
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        # Validate required fields
        if 'incident_id' not in data:
            return jsonify({
                'success': False,
                'error': 'incident_id is required'
            }), 400
        
        # Extract parameters
        incident_id = data['incident_id']
        task_data = {
            'title': data.get('title'),
            'description': data.get('description'),
            'template': data.get('template'),
            'estimated_duration': data.get('estimated_duration'),
            'priority': data.get('priority'),
            'location': data.get('location'),
            'latitude': data.get('latitude'),
            'longitude': data.get('longitude'),
            'required_qualifications': data.get('required_qualifications'),
            'hazards_identified': data.get('hazards_identified'),
            'steps': data.get('steps'),
            'conditional_branches': data.get('conditional_branches'),
            'tags': data.get('tags', [])
        }
        
        # Create work order
        created_by = data.get('created_by', 'planner')
        work_order, warnings = TaskService.create_work_order(
            incident_id=UUID(incident_id),
            task_data=task_data,
            created_by=created_by
        )
        
        logger.info(f"Work order {work_order.work_order_number} created successfully")
        
        return jsonify({
            'success': True,
            'work_order': work_order.to_dict(),
            'warnings': warnings
        }), 201
        
    except ValidationError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Validation failed',
            'details': str(e)
        }), 400
        
    except ValueError as e:
        logger.warning(f"Value error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404
        
    except Exception as e:
        logger.error(f"Error creating work order: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500


@bp.route('/<work_order_id>', methods=['GET'])
def get_work_order(work_order_id: str):
    """
    Fetch work order details by ID.
    
    GET /api/v1/tasks/{work_order_id}
    
    Response:
    {
        "success": true,
        "work_order": {
            "id": "uuid",
            "work_order_number": "WO-2025-0001",
            "incident_id": "uuid",
            "status": "assigned",
            "priority": "immediate",
            "title": "Transformer inspection",
            "steps": [...],
            "resources_needed": {...},
            "safety_checklist": {...},
            "assigned_crew_id": "uuid",
            "scheduled_start": "2025-10-29T11:00:00Z",
            "target_completion": "2025-10-29T13:00:00Z",
            "sla_status": "on_track",
            ...
        }
    }
    """
    try:
        # Get work order
        work_order = TaskService.get_work_order(UUID(work_order_id))
        
        if not work_order:
            return jsonify({
                'success': False,
                'error': 'Work order not found'
            }), 404
        
        return jsonify({
            'success': True,
            'work_order': work_order.to_dict()
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid work order ID'
        }), 400
        
    except Exception as e:
        logger.error(f"Error fetching work order: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/<work_order_id>', methods=['PUT'])
def update_work_order_status(work_order_id: str):
    """
    Update work order status.
    
    PUT /api/v1/tasks/{work_order_id}
    
    Request Body:
    {
        "status": "assigned|in_progress|completed|verified|cancelled",
        "updated_by": "scheduler|crew_chief|system",  # optional
        "notes": "Status update notes"  # optional
    }
    
    Response:
    {
        "success": true,
        "work_order": {
            "id": "uuid",
            "work_order_number": "WO-2025-0001",
            "status": "in_progress",
            "actual_start": "2025-10-29T11:05:00Z",
            ...
        }
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data or 'status' not in data:
            return jsonify({
                'success': False,
                'error': 'status is required'
            }), 400
        
        # Parse new status
        try:
            new_status = WorkOrderStatus(data['status'])
        except ValueError:
            return jsonify({
                'success': False,
                'error': f"Invalid status: {data['status']}"
            }), 400
        
        # Update status
        updated_by = data.get('updated_by', 'system')
        notes = data.get('notes')
        
        work_order = TaskService.update_work_order_status(
            work_order_id=UUID(work_order_id),
            new_status=new_status,
            updated_by=updated_by,
            notes=notes
        )
        
        logger.info(
            f"Work order {work_order.work_order_number} status updated to "
            f"{new_status.value}"
        )
        
        return jsonify({
            'success': True,
            'work_order': work_order.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"Value error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error updating work order: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/incident/<incident_id>', methods=['GET'])
def list_work_orders_by_incident(incident_id: str):
    """
    List all work orders for an incident.
    
    GET /api/v1/tasks/incident/{incident_id}
    
    Query Parameters:
    - status: Filter by status (optional)
    - priority: Filter by priority (optional)
    
    Response:
    {
        "success": true,
        "incident_id": "uuid",
        "work_orders": [
            {
                "id": "uuid",
                "work_order_number": "WO-2025-0001",
                "status": "assigned",
                "priority": "immediate",
                ...
            }
        ],
        "total": 3
    }
    """
    try:
        # Get query parameters
        status_filter = request.args.get('status')
        priority_filter = request.args.get('priority')
        
        # Parse filters if provided
        status = None
        if status_filter:
            try:
                status = WorkOrderStatus(status_filter)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f"Invalid status: {status_filter}"
                }), 400
        
        priority = None
        if priority_filter:
            try:
                priority = WorkOrderPriority(priority_filter)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f"Invalid priority: {priority_filter}"
                }), 400
        
        # Get work orders
        work_orders = TaskService.list_work_orders(
            incident_id=UUID(incident_id),
            status=status,
            priority=priority
        )
        
        return jsonify({
            'success': True,
            'incident_id': incident_id,
            'work_orders': [wo.to_dict() for wo in work_orders],
            'total': len(work_orders)
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid incident ID'
        }), 400
        
    except Exception as e:
        logger.error(f"Error listing work orders: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# ADDITIONAL WORK ORDER OPERATIONS
# ============================================================================

@bp.route('/', methods=['GET'])
def list_all_work_orders():
    """
    List all work orders with optional filtering.
    
    GET /api/v1/tasks
    
    Query Parameters:
    - status: Filter by status
    - priority: Filter by priority
    - assigned_crew_id: Filter by assigned crew
    - limit: Max results (default: 100)
    - offset: Pagination offset (default: 0)
    
    Response:
    {
        "success": true,
        "work_orders": [...],
        "total": 25,
        "limit": 100,
        "offset": 0
    }
    """
    try:
        # Get query parameters
        status_filter = request.args.get('status')
        priority_filter = request.args.get('priority')
        assigned_crew_id = request.args.get('assigned_crew_id')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Parse filters
        status = WorkOrderStatus(status_filter) if status_filter else None
        priority = WorkOrderPriority(priority_filter) if priority_filter else None
        crew_id = UUID(assigned_crew_id) if assigned_crew_id else None
        
        # Get work orders
        work_orders = TaskService.list_work_orders(
            status=status,
            priority=priority,
            assigned_crew_id=crew_id,
            limit=limit,
            offset=offset
        )
        
        return jsonify({
            'success': True,
            'work_orders': [wo.to_dict() for wo in work_orders],
            'total': len(work_orders),
            'limit': limit,
            'offset': offset
        }), 200
        
    except Exception as e:
        logger.error(f"Error listing work orders: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/<work_order_id>/assign', methods=['POST'])
def assign_crew(work_order_id: str):
    """
    Assign crew to work order (called by Scheduler).
    
    POST /api/v1/tasks/{work_order_id}/assign
    
    Request Body:
    {
        "crew_id": "uuid",
        "assigned_by": "scheduler"  # optional
    }
    
    Response:
    {
        "success": true,
        "work_order": {...},
        "message": "Crew TEAM-ALPHA assigned to work order WO-2025-0001"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'crew_id' not in data:
            return jsonify({
                'success': False,
                'error': 'crew_id is required'
            }), 400
        
        assigned_by = data.get('assigned_by', 'scheduler')
        
        work_order = TaskService.assign_crew_to_work_order(
            work_order_id=UUID(work_order_id),
            crew_id=UUID(data['crew_id']),
            assigned_by=assigned_by
        )
        
        return jsonify({
            'success': True,
            'work_order': work_order.to_dict(),
            'message': f"Crew assigned to work order {work_order.work_order_number}"
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error assigning crew: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/<work_order_id>/validate', methods=['POST'])
def validate_work_order(work_order_id: str):
    """
    Validate work order data.
    
    POST /api/v1/tasks/{work_order_id}/validate
    
    Request Body:
    {
        "title": "string",
        "description": "string",
        "estimated_duration": 120,
        ...
    }
    
    Response:
    {
        "valid": true,
        "errors": []
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        validation_result = TaskService.validate_work_order(data)
        
        return jsonify(validation_result), 200
        
    except Exception as e:
        logger.error(f"Error validating work order: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/dependencies/<incident_id>', methods=['GET'])
def get_dependencies(incident_id: str):
    """
    Calculate work order dependencies for incident.
    
    GET /api/v1/tasks/dependencies/{incident_id}
    
    Response:
    {
        "success": true,
        "dependencies": {
            "WO-2025-0001": [],
            "WO-2025-0002": ["WO-2025-0001"],
            "WO-2025-0003": ["WO-2025-0001"]
        }
    }
    """
    try:
        dependencies = TaskService.calculate_work_order_dependencies(
            UUID(incident_id)
        )
        
        return jsonify({
            'success': True,
            'incident_id': incident_id,
            'dependencies': dependencies
        }), 200
        
    except Exception as e:
        logger.error(f"Error calculating dependencies: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# Export blueprint
__all__ = ['bp']
