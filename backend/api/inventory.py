# api/inventory.py
"""
AEGIS-9 Inventory API

REST endpoints for parts catalog, stock management, and procurement
(Supply agent domain). Implements three-tier fulfillment strategy with
FEMA PDAT-compliant procurement procedures.

Primary Agent: Supply
Related Agents: Planner (resource requirements), Auditor (cost tracking)

Implements watsonx Orchestrate Tools:
- Tool 32: Parts Search
- Tool 33: Stock Availability Checker
- Tool 34: Parts Reservation
- Tool 35: Vendor Lookup
- Tool 36: Procurement Cost Calculator

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from flask import Blueprint, request, jsonify
from typing import Dict, Any
from datetime import datetime
from uuid import UUID

from services.inventory_service import InventoryService
from utils.validators import ValidationError

logger = logging.getLogger(__name__)

# Create blueprint
bp = Blueprint('inventory', __name__)


# ============================================================================
# PARTS CATALOG ENDPOINTS (Tool 32)
# ============================================================================

@bp.route('/search', methods=['GET'])
def search_parts():
    """
    Search parts catalog with keyword matching.
    
    Implements Tool 32: Parts Search
    
    GET /api/v1/inventory/search?query=thermal&category=equipment&limit=20
    
    Query Parameters:
    - query: Search keywords (required)
    - category: Filter by category (optional)
    - limit: Max results (optional, default 20)
    
    Response:
    {
        "success": true,
        "results": [
            {
                "item_key": "thermal_camera",
                "item_id": "THERM-CAM-12",
                "name": "FLIR E75 Thermal Imaging Camera",
                "category": "specialized_equipment",
                "quantity_available": 2,
                "quantity_total": 3,
                "location": "Equipment Yard, Building A, Bay 3, Shelf 2B",
                "unit_cost": 0.00,
                "specifications": {...},
                "in_stock": true
            }
        ],
        "total": 1,
        "query": "thermal"
    }
    """
    try:
        # Get query parameters
        query = request.args.get('query')
        if not query:
            return jsonify({
                'success': False,
                'error': 'query parameter is required'
            }), 400
        
        category = request.args.get('category')
        limit = int(request.args.get('limit', 20))
        
        # Search parts
        results = InventoryService.search_parts(
            query=query,
            category=category,
            limit=limit
        )
        
        logger.info(f"Parts search: '{query}' returned {len(results)} results")
        
        return jsonify({
            'success': True,
            'results': results,
            'total': len(results),
            'query': query,
            'category': category
        }), 200
        
    except Exception as e:
        logger.error(f"Error searching parts: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# STOCK AVAILABILITY ENDPOINTS (Tool 33)
# ============================================================================

@bp.route('/stock', methods=['POST'])
def check_stock():
    """
    Check stock availability for specific item and quantity.
    
    Implements Tool 33: Stock Availability Checker
    
    POST /api/v1/inventory/stock
    
    Request Body:
    {
        "part_name": "thermal_camera",
        "quantity": 1
    }
    
    Response:
    {
        "success": true,
        "available": true,
        "status": "AVAILABLE",
        "item_id": "THERM-CAM-12",
        "item_name": "FLIR E75 Thermal Imaging Camera",
        "requested_quantity": 1,
        "available_quantity": 2,
        "total_quantity": 3,
        "reserved_quantity": 1,
        "location": "Equipment Yard, Building A, Bay 3, Shelf 2B",
        "unit_cost": 0.00,
        "total_cost": 0.00,
        "specifications": {...}
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'part_name' not in data:
            return jsonify({
                'success': False,
                'error': 'part_name is required'
            }), 400
        
        part_name = data['part_name']
        quantity = data.get('quantity', 1)
        
        # Check stock
        result = InventoryService.check_stock(part_name, quantity)
        
        logger.info(
            f"Stock check: {part_name} qty={quantity} - "
            f"status={result.get('status')}"
        )
        
        return jsonify({
            'success': True,
            **result
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking stock: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/low-stock', methods=['GET'])
def get_low_stock_alerts():
    """
    Get items at or below reorder threshold.
    
    GET /api/v1/inventory/low-stock
    
    Response:
    {
        "success": true,
        "alerts": [
            {
                "item_id": "OIL-TRANS-50G",
                "item_name": "Transformer Insulating Oil",
                "category": "material",
                "available_quantity": 90,
                "reorder_threshold": 100,
                "shortage_quantity": 11,
                "lead_time_days": 5,
                "recommended_order_quantity": 111,
                "priority": "HIGH",
                "location": "Equipment Yard, Building A, Bay 12"
            }
        ],
        "total_alerts": 1
    }
    """
    try:
        alerts = InventoryService.get_low_stock_alerts()
        
        logger.info(f"Low stock alerts: {len(alerts)} items")
        
        return jsonify({
            'success': True,
            'alerts': alerts,
            'total_alerts': len(alerts)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting low stock alerts: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# PARTS RESERVATION ENDPOINTS (Tool 34)
# ============================================================================

@bp.route('/reserve', methods=['POST'])
def reserve_parts():
    """
    Reserve parts for work order (Tier 1/2/3 fulfillment).
    
    Implements Tool 34: Parts Reservation
    
    POST /api/v1/inventory/reserve
    
    Request Body:
    {
        "part_name": "thermal_camera",
        "quantity": 1,
        "work_order_id": "uuid",
        "needed_by": "2025-10-29T11:00:00Z",
        "reserved_by": "supply",  # optional
        "is_critical": true  # optional, default true
    }
    
    Response (Tier 1 - Inventory):
    {
        "success": true,
        "reservation": {
            "id": "uuid",
            "reservation_number": "RES-2025-1029-001",
            "status": "reserved",
            ...
        },
        "fulfillment": {
            "tier": "TIER_1_INVENTORY",
            "status": "RESERVED",
            "item": "FLIR E75 Thermal Imaging Camera",
            "quantity": 1,
            "pickup_location": "Equipment Yard, Building A, Bay 3",
            "pickup_by": "2025-10-29T11:00:00Z",
            "cost": 0.00,
            "fulfillment_time_minutes": 5,
            "message": "AVAILABLE - Item reserved. Pickup: Equipment Yard..."
        }
    }
    
    Response (Tier 2 - Procurement):
    {
        "success": true,
        "reservation": {...},
        "fulfillment": {
            "tier": "TIER_2_PROCUREMENT",
            "status": "PENDING_APPROVAL",
            "vendor": "Industrial Equipment Supply Co.",
            "delivery_time_hours": 2,
            "procurement_method": "rental",
            "total_cost": 350.00,
            "financial_authority": "supervisor",
            "approval_required": true,
            "message": "NOT IN STOCK - Procurement initiated..."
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
        
        # Validate required fields
        required_fields = ['part_name', 'quantity', 'work_order_id', 'needed_by']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Parse parameters
        part_name = data['part_name']
        quantity = int(data['quantity'])
        work_order_id = UUID(data['work_order_id'])
        needed_by_str = data['needed_by']
        needed_by = datetime.fromisoformat(needed_by_str.replace('Z', '+00:00'))
        reserved_by = data.get('reserved_by', 'supply')
        is_critical = data.get('is_critical', True)
        
        # Reserve parts
        reservation, fulfillment = InventoryService.reserve_parts(
            part_name=part_name,
            quantity=quantity,
            work_order_id=work_order_id,
            needed_by=needed_by,
            reserved_by=reserved_by,
            is_critical=is_critical
        )
        
        logger.info(
            f"Parts reserved: {part_name} qty={quantity} - "
            f"tier={fulfillment.get('tier')}"
        )
        
        return jsonify({
            'success': True,
            'reservation': reservation.to_dict() if reservation else None,
            'fulfillment': fulfillment
        }), 201
        
    except ValidationError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except ValueError as e:
        logger.warning(f"Value error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404
        
    except Exception as e:
        logger.error(f"Error reserving parts: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# VENDOR LOOKUP ENDPOINTS (Tool 35)
# ============================================================================

@bp.route('/vendors', methods=['POST'])
def lookup_vendors():
    """
    Lookup emergency vendors for procurement (Tier 2).
    
    Implements Tool 35: Vendor Lookup
    
    POST /api/v1/inventory/vendors
    
    Request Body:
    {
        "part_name": "thermal_camera",
        "delivery_time_hours": 4  # optional, max acceptable delivery time
    }
    
    Response:
    {
        "success": true,
        "vendors": [
            {
                "vendor": "Industrial Equipment Supply Co.",
                "contact": "24/7 Emergency: +1-555-0300",
                "delivery_option": "rush_2hr",
                "delivery_time_hours": 2,
                "delivery_cost": 150,
                "availability": "rental",
                "stock_status": "available",
                "rental_rate_per_day": 200,
                "procurement_method": "rental"
            }
        ],
        "total_vendors": 1,
        "part_name": "thermal_camera"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'part_name' not in data:
            return jsonify({
                'success': False,
                'error': 'part_name is required'
            }), 400
        
        part_name = data['part_name']
        delivery_time_hours = data.get('delivery_time_hours')
        
        # Lookup vendors
        vendors = InventoryService.get_vendor_for_part(
            part_name=part_name,
            delivery_time_hours=delivery_time_hours
        )
        
        logger.info(f"Vendor lookup: {part_name} - {len(vendors)} vendors found")
        
        return jsonify({
            'success': True,
            'vendors': vendors,
            'total_vendors': len(vendors),
            'part_name': part_name
        }), 200
        
    except Exception as e:
        logger.error(f"Error looking up vendors: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# PROCUREMENT COST CALCULATOR (Tool 36)
# ============================================================================

@bp.route('/cost-estimate', methods=['POST'])
def estimate_procurement_cost():
    """
    Calculate estimated procurement costs for parts list.
    
    Implements Tool 36: Procurement Cost Calculator
    
    POST /api/v1/inventory/cost-estimate
    
    Request Body:
    {
        "parts_list": [
            {
                "part_name": "thermal_camera",
                "quantity": 1,
                "delivery_option": "rush_2hr",  # optional
                "rental_days": 3  # optional, for rental equipment
            },
            {
                "part_name": "transformer_oil",
                "quantity": 50
            }
        ],
        "include_delivery": true  # optional, default true
    }
    
    Response:
    {
        "success": true,
        "cost_estimate": {
            "items": [
                {
                    "item": "thermal_camera",
                    "quantity": 1,
                    "source": "procurement",
                    "vendor": "Industrial Equipment Supply Co.",
                    "procurement_method": "rental",
                    "unit_cost": 200,
                    "rental_days": 3,
                    "item_cost": 600,
                    "delivery_option": "rush_2hr",
                    "delivery_time_hours": 2,
                    "delivery_cost": 150,
                    "total_cost": 750
                },
                {
                    "item": "transformer_oil",
                    "quantity": 50,
                    "source": "inventory",
                    "unit_cost": 12.50,
                    "item_cost": 625.00,
                    "delivery_cost": 0,
                    "total_cost": 625.00
                }
            ],
            "subtotal_parts": 625.00,
            "subtotal_rentals": 600.00,
            "subtotal": 1225.00,
            "delivery_costs": 150.00,
            "total": 1375.00,
            "financial_authority": "auto_approve",
            "fema_eligible": true,
            "approval_required": false,
            "estimated_delivery_hours": 2
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'parts_list' not in data:
            return jsonify({
                'success': False,
                'error': 'parts_list is required'
            }), 400
        
        parts_list = data['parts_list']
        include_delivery = data.get('include_delivery', True)
        
        # Estimate costs
        cost_estimate = InventoryService.estimate_procurement_cost(
            parts_list=parts_list,
            include_delivery=include_delivery
        )
        
        logger.info(
            f"Cost estimate: {len(parts_list)} items, "
            f"total=${cost_estimate['total']}"
        )
        
        return jsonify({
            'success': True,
            'cost_estimate': cost_estimate
        }), 200
        
    except Exception as e:
        logger.error(f"Error estimating costs: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# RESERVATION MANAGEMENT
# ============================================================================

@bp.route('/reservations/<work_order_id>', methods=['GET'])
def get_reservations_for_work_order(work_order_id: str):
    """
    Get all reservations for a work order.
    
    GET /api/v1/inventory/reservations/{work_order_id}
    
    Response:
    {
        "success": true,
        "work_order_id": "uuid",
        "reservations": [
            {
                "id": "uuid",
                "reservation_number": "RES-2025-1029-001",
                "item_name": "FLIR E75 Thermal Imaging Camera",
                "quantity": 1,
                "status": "reserved",
                "pickup_location": "Equipment Yard...",
                ...
            }
        ],
        "total": 2
    }
    """
    try:
        from models.reservation import Reservation
        
        reservations = Reservation.query.filter_by(
            work_order_id=work_order_id
        ).all()
        
        return jsonify({
            'success': True,
            'work_order_id': work_order_id,
            'reservations': [r.to_dict() for r in reservations],
            'total': len(reservations)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting reservations: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# Export blueprint
__all__ = ['bp']
