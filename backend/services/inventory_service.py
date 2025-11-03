# services/inventory_service.py
"""
AEGIS-9 Inventory Service

Business logic for parts catalog, stock management, and reservation tracking
(Supply agent domain). Implements three-tier fulfillment strategy and FEMA
PDAT-compliant procurement procedures.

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
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from uuid import UUID
import json

from database import db
from models.reservation import (
    Reservation, ResourceType, ReservationStatus,
    PriorityLevel, ProcurementMethod
)
from models.work_order import WorkOrder
from models.audit_log import AuditLog, AgentType, ActionType, ResourceType as AuditResourceType
from utils.validators import validate_uuid, ValidationError

logger = logging.getLogger(__name__)


class InventoryService:
    """
    Business logic service for inventory and procurement management.
    
    Implements Supply agent three-tier fulfillment strategy:
    - Tier 1: Inventory query (70-80%, <5min)
    - Tier 2: Emergency procurement (15-20%, 1-4hrs)
    - Tier 3: Alternative solutions (5-10%, variable)
    
    Reference: Supply Agent Specification (FEMA PDAT, UNHCR Warehouse SOP)
    """
    
    # Tier 1: Inventory database (mock data for prototype)
    # In production, this would connect to real inventory management system
    INVENTORY_DATABASE = {
        'thermal_camera': {
            'item_id': 'THERM-CAM-12',
            'name': 'FLIR E75 Thermal Imaging Camera',
            'category': 'specialized_equipment',
            'quantity_available': 2,
            'quantity_total': 3,
            'location': 'Equipment Yard, Building A, Bay 3, Shelf 2B',
            'unit_cost': 0.00,  # Owned equipment
            'specifications': {
                'model': 'FLIR E75',
                'temperature_range': '-20°C to 650°C',
                'resolution': '320x240',
                'calibration_date': '2025-08-15'
            },
            'reorder_threshold': 1,
            'lead_time_days': 7
        },
        'voltage_detector': {
            'item_id': 'VOLT-DET-08',
            'name': 'High Voltage Detector 35kV',
            'category': 'equipment',
            'quantity_available': 5,
            'quantity_total': 8,
            'location': 'Equipment Yard, Building A, Bay 1',
            'unit_cost': 0.00,
            'specifications': {'rating': '35kV', 'type': 'non-contact'},
            'reorder_threshold': 2,
            'lead_time_days': 3
        },
        'transformer_oil': {
            'item_id': 'OIL-TRANS-50G',
            'name': 'Transformer Insulating Oil',
            'category': 'material',
            'quantity_available': 450,  # gallons
            'quantity_total': 500,
            'location': 'Equipment Yard, Building A, Bay 12',
            'unit_cost': 12.50,  # per gallon
            'specifications': {'grade': 'ASTM D3487', 'dielectric_strength': '30kV'},
            'reorder_threshold': 100,
            'lead_time_days': 5
        },
        'arc_flash_suit': {
            'item_id': 'PPE-ARC-40',
            'name': 'Arc Flash Protection Suit 40 cal/cm²',
            'category': 'safety_equipment',
            'quantity_available': 8,
            'quantity_total': 10,
            'location': 'Equipment Yard, Building B, PPE Storage',
            'unit_cost': 0.00,
            'specifications': {'rating': '40 cal/cm²', 'standard': 'NFPA 70E'},
            'reorder_threshold': 3,
            'lead_time_days': 10
        },
        'rubber_gloves': {
            'item_id': 'PPE-GLOVE-17KV',
            'name': 'Class 2 Rubber Insulating Gloves 17kV',
            'category': 'safety_equipment',
            'quantity_available': 12,  # pairs
            'quantity_total': 15,
            'location': 'Equipment Yard, Building B, PPE Storage',
            'unit_cost': 0.00,
            'specifications': {'class': '2', 'voltage': '17kV', 'test_date': '2025-09-01'},
            'reorder_threshold': 5,
            'lead_time_days': 7
        }
    }
    
    # Tier 2: Vendor database for emergency procurement
    VENDOR_DATABASE = {
        'thermal_camera': [
            {
                'vendor': 'Industrial Equipment Supply Co.',
                'contact': '24/7 Emergency: +1-555-0300',
                'delivery_options': {
                    'rush_2hr': {'time_hours': 2, 'cost': 150, 'availability': 'rental'},
                    'standard_4hr': {'time_hours': 4, 'cost': 100, 'availability': 'rental'},
                    'next_day': {'time_hours': 24, 'cost': 50, 'availability': 'rental'}
                },
                'rental_rate_per_day': 200,
                'purchase_price': 2500,
                'stock_status': 'available'
            }
        ],
        'transformer_75kva': [
            {
                'vendor': 'Power Systems Inc.',
                'contact': 'Emergency: +1-555-0400',
                'delivery_options': {
                    'rush_same_day': {'time_hours': 8, 'cost': 500, 'availability': 'in_stock'},
                    'next_day': {'time_hours': 24, 'cost': 200, 'availability': 'in_stock'}
                },
                'unit_price': 18500,
                'lead_time_days': 1,
                'stock_status': 'available'
            },
            {
                'vendor': 'Transformer Depot',
                'contact': '+1-555-0401',
                'delivery_options': {
                    'standard': {'time_hours': 48, 'cost': 100, 'availability': 'order'}
                },
                'unit_price': 17800,
                'lead_time_days': 14,
                'stock_status': 'made_to_order'
            }
        ]
    }
    
    # Financial authority thresholds per FEMA PDAT
    FINANCIAL_AUTHORITY = {
        'auto_approve': 5000,      # $0-5K: Auto-approve
        'supervisor': 25000,       # $5K-25K: Supervisor approval
        'executive': float('inf')  # >$25K: Executive/Governor approval
    }
    
    # Tier 3: Mutual aid partners
    MUTUAL_AID_PARTNERS = [
        {'organization': 'Northern Power District', 'contact': '+1-555-0500'},
        {'organization': 'Metro Utilities Consortium', 'contact': '+1-555-0501'}
    ]
    
    @staticmethod
    def search_parts(
        query: str,
        category: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Full-text search for parts in inventory catalog.
        
        Implements Tool 32: Parts Search
        
        Args:
            query: Search query (item name, part number, keywords)
            category: Optional category filter
            limit: Maximum results to return
            
        Returns:
            List of matching inventory items
        """
        logger.info(f"Searching parts: query='{query}', category={category}")
        
        results = []
        query_lower = query.lower()
        
        for key, item in InventoryService.INVENTORY_DATABASE.items():
            # Check if query matches item name, ID, or keywords
            matches = (
                query_lower in item['name'].lower() or
                query_lower in item['item_id'].lower() or
                query_lower in key
            )
            
            # Apply category filter
            if category and item['category'] != category:
                matches = False
            
            if matches:
                results.append({
                    'item_key': key,
                    'item_id': item['item_id'],
                    'name': item['name'],
                    'category': item['category'],
                    'quantity_available': item['quantity_available'],
                    'quantity_total': item['quantity_total'],
                    'location': item['location'],
                    'unit_cost': item['unit_cost'],
                    'specifications': item['specifications'],
                    'in_stock': item['quantity_available'] > 0
                })
        
        # Sort by availability (in stock first)
        results.sort(key=lambda x: (not x['in_stock'], x['name']))
        
        logger.info(f"Found {len(results)} matching items")
        return results[:limit]
    
    @staticmethod
    def check_stock(
        part_name: str,
        quantity: int = 1
    ) -> Dict[str, Any]:
        """
        Check stock availability for specific item and quantity.
        
        Implements Tool 33: Stock Availability Checker
        
        Args:
            part_name: Item name or key
            quantity: Required quantity
            
        Returns:
            Stock availability details
        """
        logger.info(f"Checking stock: {part_name}, quantity={quantity}")
        
        # Normalize part name to key
        part_key = part_name.lower().replace(' ', '_').replace('-', '_')
        
        # Check if item exists in inventory
        if part_key not in InventoryService.INVENTORY_DATABASE:
            # Search for similar items
            search_results = InventoryService.search_parts(part_name, limit=3)
            return {
                'available': False,
                'status': 'NOT_IN_INVENTORY',
                'message': f"Item '{part_name}' not found in inventory",
                'suggestions': search_results
            }
        
        item = InventoryService.INVENTORY_DATABASE[part_key]
        
        # Check quantity availability
        available_qty = item['quantity_available']
        sufficient = available_qty >= quantity
        
        # Calculate reserved quantity
        reserved_qty = item['quantity_total'] - available_qty
        
        result = {
            'available': sufficient,
            'status': 'AVAILABLE' if sufficient else 'INSUFFICIENT_STOCK',
            'item_id': item['item_id'],
            'item_name': item['name'],
            'requested_quantity': quantity,
            'available_quantity': available_qty,
            'total_quantity': item['quantity_total'],
            'reserved_quantity': reserved_qty,
            'location': item['location'],
            'unit_cost': item['unit_cost'],
            'total_cost': item['unit_cost'] * quantity if item['unit_cost'] > 0 else 0,
            'specifications': item['specifications']
        }
        
        # Add warning if approaching reorder threshold
        if available_qty <= item['reorder_threshold']:
            result['warning'] = (
                f"LOW STOCK: Available quantity ({available_qty}) at or below "
                f"reorder threshold ({item['reorder_threshold']})"
            )
        
        logger.info(
            f"Stock check result: {result['status']}, "
            f"available={available_qty}/{quantity}"
        )
        
        return result
    
    @staticmethod
    def reserve_parts(
        part_name: str,
        quantity: int,
        work_order_id: UUID,
        needed_by: datetime,
        reserved_by: str = 'supply',
        is_critical: bool = True
    ) -> Tuple[Reservation, Dict[str, Any]]:
        """
        Reserve parts for work order (Tier 1 fulfillment).
        
        Implements Tool 34: Parts Reservation
        
        Args:
            part_name: Item name or key
            quantity: Quantity to reserve
            work_order_id: UUID of work order
            needed_by: When item is needed
            reserved_by: Agent making reservation
            is_critical: Whether work cannot start without this item
            
        Returns:
            Tuple of (Reservation object, fulfillment result dict)
            
        Raises:
            ValidationError: If validation fails
            ValueError: If work order not found
        """
        validate_uuid(work_order_id)
        logger.info(
            f"Reserving: {part_name} qty={quantity} for WO={work_order_id}"
        )
        
        # Verify work order exists
        work_order = WorkOrder.query.get(str(work_order_id))
        if not work_order:
            raise ValueError(f"Work order {work_order_id} not found")
        
        # Check stock availability
        stock_check = InventoryService.check_stock(part_name, quantity)
        
        if stock_check['available']:
            # Tier 1: Reserve from inventory
            return InventoryService._reserve_from_inventory(
                stock_check,
                quantity,
                work_order,
                needed_by,
                reserved_by,
                is_critical
            )
        else:
            # Tier 2: Initiate procurement
            return InventoryService._initiate_procurement(
                part_name,
                quantity,
                work_order,
                needed_by,
                reserved_by,
                is_critical
            )
    
    @staticmethod
    def get_low_stock_alerts() -> List[Dict[str, Any]]:
        """
        Get items at or below reorder threshold.
        
        Returns:
            List of low stock alerts
        """
        logger.info("Checking for low stock alerts")
        
        alerts = []
        
        for key, item in InventoryService.INVENTORY_DATABASE.items():
            if item['quantity_available'] <= item['reorder_threshold']:
                shortage = item['reorder_threshold'] - item['quantity_available'] + 1
                
                alerts.append({
                    'item_id': item['item_id'],
                    'item_name': item['name'],
                    'category': item['category'],
                    'available_quantity': item['quantity_available'],
                    'reorder_threshold': item['reorder_threshold'],
                    'shortage_quantity': shortage,
                    'lead_time_days': item['lead_time_days'],
                    'recommended_order_quantity': shortage + item['reorder_threshold'],  # Safety stock
                    'priority': 'CRITICAL' if item['quantity_available'] == 0 else 'HIGH',
                    'location': item['location']
                })
        
        # Sort by priority and shortage
        alerts.sort(key=lambda x: (x['priority'] != 'CRITICAL', x['shortage_quantity']), reverse=True)
        
        logger.info(f"Found {len(alerts)} low stock alerts")
        return alerts
    
    @staticmethod
    def get_vendor_for_part(
        part_name: str,
        delivery_time_hours: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Lookup vendors for emergency procurement (Tier 2).
        
        Implements Tool 35: Vendor Lookup
        
        Args:
            part_name: Item name or key
            delivery_time_hours: Maximum acceptable delivery time
            
        Returns:
            List of vendor options sorted by delivery time
        """
        logger.info(f"Looking up vendors for: {part_name}")
        
        # Normalize part name
        part_key = part_name.lower().replace(' ', '_').replace('-', '_')
        
        # Check vendor database
        if part_key not in InventoryService.VENDOR_DATABASE:
            return []
        
        vendors = InventoryService.VENDOR_DATABASE[part_key]
        vendor_options = []
        
        for vendor in vendors:
            for delivery_option, details in vendor['delivery_options'].items():
                # Filter by delivery time if specified
                if delivery_time_hours and details['time_hours'] > delivery_time_hours:
                    continue
                
                option = {
                    'vendor': vendor['vendor'],
                    'contact': vendor['contact'],
                    'delivery_option': delivery_option,
                    'delivery_time_hours': details['time_hours'],
                    'delivery_cost': details['cost'],
                    'availability': details['availability'],
                    'stock_status': vendor['stock_status']
                }
                
                # Add pricing info
                if 'rental_rate_per_day' in vendor:
                    option['rental_rate_per_day'] = vendor['rental_rate_per_day']
                    option['procurement_method'] = 'rental'
                if 'unit_price' in vendor:
                    option['unit_price'] = vendor['unit_price']
                    option['procurement_method'] = 'purchase'
                if 'purchase_price' in vendor:
                    option['purchase_price'] = vendor['purchase_price']
                
                vendor_options.append(option)
        
        # Sort by delivery time (fastest first)
        vendor_options.sort(key=lambda x: x['delivery_time_hours'])
        
        logger.info(f"Found {len(vendor_options)} vendor options")
        return vendor_options
    
    @staticmethod
    def estimate_procurement_cost(
        parts_list: List[Dict[str, Any]],
        include_delivery: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate estimated procurement costs for parts list.
        
        Implements Tool 36: Procurement Cost Calculator
        
        Args:
            parts_list: List of dicts with 'part_name', 'quantity', optional 'delivery_option'
            include_delivery: Whether to include delivery surcharges
            
        Returns:
            Cost breakdown and total estimate
        """
        logger.info(f"Estimating costs for {len(parts_list)} items")
        
        cost_breakdown = []
        total_parts_cost = 0
        total_delivery_cost = 0
        total_rental_cost = 0
        
        for item in parts_list:
            part_name = item['part_name']
            quantity = item.get('quantity', 1)
            delivery_option = item.get('delivery_option', 'standard_4hr')
            rental_days = item.get('rental_days', 3)
            
            # Check inventory first
            stock_check = InventoryService.check_stock(part_name, quantity)
            
            if stock_check['available']:
                # Available in inventory
                item_cost = stock_check['total_cost']
                cost_breakdown.append({
                    'item': part_name,
                    'quantity': quantity,
                    'source': 'inventory',
                    'unit_cost': stock_check['unit_cost'],
                    'item_cost': item_cost,
                    'delivery_cost': 0,
                    'total_cost': item_cost
                })
                total_parts_cost += item_cost
            else:
                # Need to procure
                vendors = InventoryService.get_vendor_for_part(part_name)
                
                if vendors:
                    # Use first vendor (fastest delivery)
                    vendor = vendors[0]
                    
                    # Determine cost based on procurement method
                    if vendor.get('procurement_method') == 'rental':
                        item_cost = vendor.get('rental_rate_per_day', 0) * rental_days
                        total_rental_cost += item_cost
                    else:
                        item_cost = vendor.get('unit_price', 0) * quantity
                        total_parts_cost += item_cost
                    
                    delivery_cost = vendor['delivery_cost'] if include_delivery else 0
                    total_delivery_cost += delivery_cost
                    
                    cost_breakdown.append({
                        'item': part_name,
                        'quantity': quantity,
                        'source': 'procurement',
                        'vendor': vendor['vendor'],
                        'procurement_method': vendor.get('procurement_method', 'purchase'),
                        'unit_cost': vendor.get('unit_price', vendor.get('rental_rate_per_day', 0)),
                        'rental_days': rental_days if vendor.get('procurement_method') == 'rental' else None,
                        'item_cost': item_cost,
                        'delivery_option': vendor['delivery_option'],
                        'delivery_time_hours': vendor['delivery_time_hours'],
                        'delivery_cost': delivery_cost,
                        'total_cost': item_cost + delivery_cost
                    })
                else:
                    # No vendor found - flag for Tier 3
                    cost_breakdown.append({
                        'item': part_name,
                        'quantity': quantity,
                        'source': 'unavailable',
                        'item_cost': 0,
                        'delivery_cost': 0,
                        'total_cost': 0,
                        'note': 'Item not available from vendors - Tier 3 alternatives required'
                    })
        
        # Calculate totals
        subtotal = total_parts_cost + total_rental_cost
        total = subtotal + total_delivery_cost
        
        # Determine financial authority
        authority = InventoryService._determine_financial_authority(total)
        
        # Check FEMA eligibility
        fema_eligible = InventoryService._check_fema_eligibility(parts_list)
        
        result = {
            'items': cost_breakdown,
            'subtotal_parts': round(total_parts_cost, 2),
            'subtotal_rentals': round(total_rental_cost, 2),
            'subtotal': round(subtotal, 2),
            'delivery_costs': round(total_delivery_cost, 2),
            'total': round(total, 2),
            'financial_authority': authority,
            'fema_eligible': fema_eligible,
            'approval_required': authority != 'auto_approve',
            'estimated_delivery_hours': max(
                (item.get('delivery_time_hours', 0) for item in cost_breakdown),
                default=4
            )
        }
        
        logger.info(
            f"Cost estimate complete: total=${result['total']}, "
            f"authority={authority}"
        )
        
        return result
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    @staticmethod
    def _reserve_from_inventory(
        stock_check: Dict,
        quantity: int,
        work_order: WorkOrder,
        needed_by: datetime,
        reserved_by: str,
        is_critical: bool
    ) -> Tuple[Reservation, Dict]:
        """Create reservation from available inventory (Tier 1)."""
        
        # Create reservation
        reservation = Reservation(
            resource_type=ResourceType.EQUIPMENT,  # Adjust based on category
            item_id=stock_check['item_id'],
            item_name=stock_check['item_name'],
            quantity=quantity,
            work_order_id=str(work_order.id),
            status=ReservationStatus.RESERVED,
            priority=InventoryService._map_work_order_priority(work_order.priority),
            is_critical=is_critical,
            needed_by=needed_by,
            required_until=needed_by + timedelta(hours=work_order.estimated_duration / 60),
            pickup_location=stock_check['location'],
            procurement_method=ProcurementMethod.INVENTORY,
            total_cost=stock_check['total_cost'],
            reserved_by=reserved_by
        )
        
        db.session.add(reservation)
        db.session.commit()
        
        # Create audit log
        InventoryService._create_audit_log(
            action_type=ActionType.RESOURCE_RESERVED,
            reservation=reservation,
            work_order=work_order
        )
        
        result = {
            'tier': 'TIER_1_INVENTORY',
            'status': 'RESERVED',
            'reservation_id': str(reservation.id),
            'reservation_number': reservation.reservation_number,
            'item': stock_check['item_name'],
            'quantity': quantity,
            'pickup_location': stock_check['location'],
            'pickup_by': needed_by.isoformat(),
            'cost': stock_check['total_cost'],
            'fulfillment_time_minutes': 5,
            'message': f"AVAILABLE - {stock_check['item_name']} ({quantity}) reserved. Pickup: {stock_check['location']}"
        }
        
        return reservation, result
    
    @staticmethod
    def _initiate_procurement(
        part_name: str,
        quantity: int,
        work_order: WorkOrder,
        needed_by: datetime,
        reserved_by: str,
        is_critical: bool
    ) -> Tuple[Reservation, Dict]:
        """Initiate emergency procurement (Tier 2)."""
        
        # Get vendor options
        vendors = InventoryService.get_vendor_for_part(part_name)
        
        if not vendors:
            # No vendors available - Tier 3 alternatives needed
            return None, {
                'tier': 'TIER_3_ALTERNATIVES',
                'status': 'UNAVAILABLE',
                'message': f"NOT IN STOCK - {part_name} unavailable from vendors. Alternative solutions required.",
                'recommendations': [
                    'Check mutual aid partners',
                    'Identify substitute equipment',
                    'Consult Planner for procedural alternatives'
                ]
            }
        
        # Select best vendor (fastest delivery)
        best_vendor = vendors[0]
        
        # Determine procurement method and cost
        if 'rental_rate_per_day' in best_vendor:
            procurement_method = ProcurementMethod.RENTAL
            rental_days = 3  # Default
            total_cost = best_vendor['rental_rate_per_day'] * rental_days + best_vendor['delivery_cost']
        else:
            procurement_method = ProcurementMethod.EMERGENCY_PROCUREMENT
            total_cost = best_vendor['unit_price'] * quantity + best_vendor['delivery_cost']
        
        # Check financial authority
        authority = InventoryService._determine_financial_authority(total_cost)
        
        # Create reservation with pending status
        reservation = Reservation(
            resource_type=ResourceType.EQUIPMENT,
            item_name=part_name,
            quantity=quantity,
            work_order_id=str(work_order.id),
            status=ReservationStatus.PENDING,
            priority=InventoryService._map_work_order_priority(work_order.priority),
            is_critical=is_critical,
            needed_by=needed_by,
            procurement_method=procurement_method,
            vendor_name=best_vendor['vendor'],
            vendor_contact=best_vendor['contact'],
            delivery_eta=datetime.utcnow() + timedelta(hours=best_vendor['delivery_time_hours']),
            delivery_option=best_vendor['delivery_option'],
            total_cost=total_cost,
            approval_authority=authority,
            reserved_by=reserved_by
        )
        
        db.session.add(reservation)
        db.session.commit()
        
        # Create audit log
        InventoryService._create_audit_log(
            action_type=ActionType.PROCUREMENT_INITIATED,
            reservation=reservation,
            work_order=work_order
        )
        
        result = {
            'tier': 'TIER_2_PROCUREMENT',
            'status': 'PENDING_APPROVAL' if authority != 'auto_approve' else 'APPROVED',
            'reservation_id': str(reservation.id),
            'reservation_number': reservation.reservation_number,
            'item': part_name,
            'quantity': quantity,
            'vendor': best_vendor['vendor'],
            'vendor_contact': best_vendor['contact'],
            'delivery_option': best_vendor['delivery_option'],
            'delivery_time_hours': best_vendor['delivery_time_hours'],
            'delivery_cost': best_vendor['delivery_cost'],
            'procurement_method': procurement_method.value,
            'total_cost': total_cost,
            'financial_authority': authority,
            'approval_required': authority != 'auto_approve',
            'message': (
                f"NOT IN STOCK - Procurement initiated. "
                f"Vendor: {best_vendor['vendor']}, "
                f"Delivery: {best_vendor['delivery_time_hours']}hrs, "
                f"Cost: ${total_cost}"
            )
        }
        
        return reservation, result
    
    @staticmethod
    def _map_work_order_priority(wo_priority) -> PriorityLevel:
        """Map work order priority to reservation priority."""
        from models.work_order import WorkOrderPriority
        
        mapping = {
            WorkOrderPriority.IMMEDIATE: PriorityLevel.IMMEDIATE,
            WorkOrderPriority.HIGH: PriorityLevel.HIGH,
            WorkOrderPriority.MEDIUM: PriorityLevel.MEDIUM,
            WorkOrderPriority.LOW: PriorityLevel.LOW
        }
        return mapping.get(wo_priority, PriorityLevel.MEDIUM)
    
    @staticmethod
    def _determine_financial_authority(cost: float) -> str:
        """Determine approval authority based on cost (FEMA PDAT thresholds)."""
        if cost <= InventoryService.FINANCIAL_AUTHORITY['auto_approve']:
            return 'auto_approve'
        elif cost <= InventoryService.FINANCIAL_AUTHORITY['supervisor']:
            return 'supervisor'
        else:
            return 'executive'
    
    @staticmethod
    def _check_fema_eligibility(parts_list: List[Dict]) -> bool:
        """Check if procurement qualifies for FEMA reimbursement."""
        # In production, this would check against FEMA eligibility criteria
        # For prototype, assume all emergency procurements are eligible
        return True
    
    @staticmethod
    def _create_audit_log(
        action_type: ActionType,
        reservation: Reservation,
        work_order: WorkOrder
    ):
        """Create audit log entry for inventory action."""
        audit_log = AuditLog(
            agent_name=AgentType.SUPPLY,
            action_type=action_type,
            action_description=f"Resource reservation {reservation.reservation_number} for {work_order.work_order_number}",
            resource_type=AuditResourceType.EQUIPMENT,
            resource_id=reservation.reservation_number,
            work_order_id=str(work_order.id),
            incident_id=str(work_order.incident_id),
            cost_impact=reservation.total_cost,
            fema_eligible=reservation.fema_eligible,
            compliance_check_result=True
        )
        
        db.session.add(audit_log)
        db.session.commit()


# Export service class
__all__ = ['InventoryService']
