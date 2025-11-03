"""
AEGIS-9 Approvals API
Endpoints for Governor Agent's XAI (Explainable AI) approval workflow.

Provides:
- /api/v1/approvals/<id> - Get approval card data with XAI rationale
- /api/v1/approvals/<id>/decide - Submit approve/reject decision
- /api/v1/approvals/pending - List all pending approvals

Author: AEGIS-9 Development Team
Version: 2.0.0
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Create blueprint
approvals_bp = Blueprint('approvals', __name__)


# ============================================================================
# APPROVAL CARD ENDPOINTS (Governor XAI Showpiece)
# ============================================================================
@approvals_bp.route('/<approval_id>', methods=['GET'])
def get_approval(approval_id):
    """
    Get XAI approval card data for Governor agent decision interface.
    
    Args:
        approval_id: Approval request ID (e.g., 'AP-001')
    
    Returns:
        JSON with decision summary, key factors, policies, confidence, alternatives
    
    Example Response:
        {
            "id": "AP-001",
            "decision_summary": "Emergency procurement of thermal camera approved...",
            "key_factors": [
                {"name": "Affected Population", "weight": 0.40, "value": "450 residents"},
                {"name": "Cost", "weight": 0.25, "value": "$4,800"}
            ],
            "policies": ["G-102", "ISO-22301"],
            "confidence": 0.85,
            "alternatives": [...],
            "uncertainties": [...]
        }
    """
    try:
        # Mock approval data (in production, query from database)
        mock_approvals = {
            'AP-001': {
                'id': 'AP-001',
                'incident_id': 'INC-2025-1030-001',
                'decision_type': 'emergency_procurement',
                'status': 'pending',
                'created_at': '2025-10-30T11:45:00Z',
                
                # XAI Decision Summary
                'decision_summary': 'Emergency procurement of thermal imaging camera approved under delegated authority (Policy G-102). Action required to assess transformer temperature anomaly affecting 450 residents. Cost within $5K threshold for VP-level approval bypass.',
                
                # Key Decision Factors (weighted)
                'key_factors': [
                    {
                        'name': 'Affected Population',
                        'weight': 0.40,
                        'value': '450 residents',
                        'rationale': 'High impact on critical services'
                    },
                    {
                        'name': 'Cost',
                        'weight': 0.25,
                        'value': '$4,800',
                        'rationale': 'Below $5K delegated authority threshold'
                    },
                    {
                        'name': 'Time Criticality',
                        'weight': 0.20,
                        'value': 'HIGH',
                        'rationale': 'Thermal anomaly requires immediate assessment'
                    },
                    {
                        'name': 'Safety Risk',
                        'weight': 0.15,
                        'value': 'MEDIUM',
                        'rationale': 'Potential transformer failure risk'
                    }
                ],
                
                # Policy Compliance (cited SOPs)
                'policies': [
                    {
                        'id': 'G-102',
                        'name': 'Emergency Procurement Policy',
                        'status': 'compliant',
                        'excerpt': 'Actions under $5K affecting <500 people may proceed with manager approval'
                    },
                    {
                        'id': 'ISO-22301',
                        'name': 'Business Continuity Standard',
                        'status': 'compliant',
                        'excerpt': 'Rapid response required for critical infrastructure threats'
                    },
                    {
                        'id': 'OSHA-1910',
                        'name': 'Electrical Safety Standard',
                        'status': 'compliant',
                        'excerpt': 'Thermal monitoring required for suspected equipment failure'
                    }
                ],
                
                # Confidence Score
                'confidence': 0.85,
                'confidence_level': 'HIGH',  # HIGH | MEDIUM | LOW
                
                # Alternative Options Considered
                'alternatives': [
                    {
                        'option': 'A',
                        'title': 'Immediate Thermal Camera Procurement (Selected)',
                        'pros': ['Fast response', 'Accurate diagnosis', 'Policy compliant'],
                        'cons': ['$4.8K cost', 'Requires vendor availability'],
                        'selected': True
                    },
                    {
                        'option': 'B',
                        'title': 'Schedule Inspection for Next Business Day',
                        'pros': ['No immediate cost', 'Use internal resources'],
                        'cons': ['24-hour delay', 'Risk escalation', 'Potential outage'],
                        'selected': False
                    },
                    {
                        'option': 'C',
                        'title': 'Deploy Backup Power Pre-emptively',
                        'pros': ['Prevents outage', 'No diagnostic delay'],
                        'cons': ['High cost ($18K)', 'May be unnecessary'],
                        'selected': False
                    }
                ],
                
                # Uncertainties & Assumptions
                'uncertainties': [
                    'Thermal camera availability: Vendor confirms 2-hour delivery (assumed reliable)',
                    'Temperature sensor accuracy: ±2°C margin of error',
                    'Transformer condition: No prior failure history (assumed stable)',
                    'Weather conditions: Light rain forecasted (low electrical risk impact)'
                ],
                
                # Trade-offs Summary
                'trade_offs': {
                    'speed_vs_cost': 'Prioritized speed (2 hours) over lowest cost ($4.8K vs $0)',
                    'accuracy_vs_convenience': 'Chose precision (thermal camera) over convenience (visual inspection)'
                },
                
                # Governor Agent Reasoning
                'governor_rationale': 'Decision aligned with FEMA CPG-101 rapid assessment protocols and NIMS Incident Command prioritization. Risk-benefit analysis favors immediate action given affected population size and safety considerations. Confidence level reflects strong policy alignment and clear factor weights.'
            },
            
            'AP-002': {
                'id': 'AP-002',
                'incident_id': 'INC-2025-1030-002',
                'decision_type': 'crew_overtime',
                'status': 'pending',
                'decision_summary': 'Overtime authorization for 4-person crew to complete emergency pole replacement. Union rules require VP approval for >8 hours. Cost: $2,400 (labor only).',
                'key_factors': [
                    {'name': 'Public Safety', 'weight': 0.50, 'value': 'CRITICAL', 'rationale': 'Live wire exposure risk'},
                    {'name': 'Union Compliance', 'weight': 0.30, 'value': 'Requires approval', 'rationale': 'Contract clause 7.3'},
                    {'name': 'Cost', 'weight': 0.20, 'value': '$2,400', 'rationale': 'Within budget allocation'}
                ],
                'confidence': 0.92,
                'confidence_level': 'HIGH'
            }
        }
        
        if approval_id not in mock_approvals:
            return jsonify({
                'success': False,
                'error': 'Approval not found',
                'message': f'No approval request with ID: {approval_id}'
            }), 404
        
        return jsonify({
            'success': True,
            'data': mock_approvals[approval_id],
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching approval {approval_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to fetch approval data',
            'message': str(e)
        }), 500


@approvals_bp.route('/<approval_id>/decide', methods=['POST'])
def submit_decision(approval_id):
    """
    Submit approve/reject decision for an approval request.
    
    Args:
        approval_id: Approval request ID
    
    Request Body:
        {
            "decision": "approve" | "reject",
            "notes": "Optional decision notes",
            "authorized_by": "User name or ID"
        }
    
    Returns:
        JSON with decision status and audit log ID
    """
    try:
        data = request.get_json()
        decision = data.get('decision', '').lower()
        notes = data.get('notes', '')
        authorized_by = data.get('authorized_by', 'Unknown User')
        
        # Validate decision
        if decision not in ['approve', 'reject']:
            return jsonify({
                'success': False,
                'error': 'Invalid decision',
                'message': 'Decision must be "approve" or "reject"'
            }), 400
        
        # In production, update database and trigger workflows
        # For now, return success response
        
        # Log to Auditor agent (in production, call audit API)
        audit_log_id = f"AUD-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        return jsonify({
            'success': True,
            'data': {
                'approval_id': approval_id,
                'decision': decision,
                'status': 'approved' if decision == 'approve' else 'rejected',
                'authorized_by': authorized_by,
                'notes': notes,
                'audit_log_id': audit_log_id,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            },
            'message': f'Approval {approval_id} has been {decision}d successfully'
        }), 200
    
    except Exception as e:
        logger.error(f"Error submitting decision for {approval_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to submit decision',
            'message': str(e)
        }), 500


@approvals_bp.route('/pending', methods=['GET'])
def get_pending_approvals():
    """
    Get list of all pending approval requests.
    
    Query Parameters:
        priority: Filter by priority (high, medium, low)
        type: Filter by decision type (emergency_procurement, crew_overtime, etc.)
    
    Returns:
        JSON array of pending approvals
    """
    try:
        priority_filter = request.args.get('priority', '').lower()
        type_filter = request.args.get('type', '').lower()
        
        # Mock pending approvals list
        pending_approvals = [
            {
                'id': 'AP-001',
                'incident_id': 'INC-2025-1030-001',
                'title': 'Emergency Thermal Camera Procurement',
                'priority': 'high',
                'type': 'emergency_procurement',
                'created_at': '2025-10-30T11:45:00Z',
                'time_remaining': '45 minutes',
                'confidence': 0.85
            },
            {
                'id': 'AP-002',
                'incident_id': 'INC-2025-1030-002',
                'title': 'Crew Overtime Authorization',
                'priority': 'high',
                'type': 'crew_overtime',
                'created_at': '2025-10-30T11:30:00Z',
                'time_remaining': '1 hour',
                'confidence': 0.92
            },
            {
                'id': 'AP-003',
                'incident_id': 'INC-2025-1029-045',
                'title': 'Vendor Contract Extension',
                'priority': 'medium',
                'type': 'contract_approval',
                'created_at': '2025-10-29T15:00:00Z',
                'time_remaining': '6 hours',
                'confidence': 0.78
            }
        ]
        
        # Apply filters
        if priority_filter:
            pending_approvals = [a for a in pending_approvals if a['priority'] == priority_filter]
        if type_filter:
            pending_approvals = [a for a in pending_approvals if a['type'] == type_filter]
        
        return jsonify({
            'success': True,
            'data': pending_approvals,
            'total': len(pending_approvals),
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching pending approvals: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to fetch pending approvals',
            'message': str(e)
        }), 500
