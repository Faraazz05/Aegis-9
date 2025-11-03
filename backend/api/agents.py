"""
AEGIS-9 Agents API
Endpoints for agent status monitoring and network visualization.

Provides:
- /api/v1/agents/status         Live status of all 7 agents
- /api/v1/agents/network        D3.js network graph data
- /api/v1/agents/<agent>/details  Individual agent details
- /api/v1/agents/metrics        Aggregate performance metrics

Author: AEGIS-9 Development Team
Version: 2.1.0
"""

from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
agents_bp = Blueprint('agents', __name__)

# ---------------------------------------------------------------------------
# Shared theme and helpers
# ---------------------------------------------------------------------------

def _now():
    return datetime.utcnow().isoformat() + 'Z'

# Consistent color system used across status, details, and network nodes
AGENT_THEME = {
    'orchestrator': {'color': '#A855F7', 'accent': '#C084FC', 'bg': '#2B1C47', 'text': '#E9D5FF'},
    'sentinel'    : {'color': '#EF4444', 'accent': '#F87171', 'bg': '#3B0D0D', 'text': '#FECACA'},
    'governor'    : {'color': '#0F62FE', 'accent': '#4589FF', 'bg': '#0B1B41', 'text': '#CFE2FF'},
    'planner'     : {'color': '#24D16C', 'accent': '#34D399', 'bg': '#062E1B', 'text': '#CFFADC'},
    'scheduler'   : {'color': '#F59E0B', 'accent': '#FBBF24', 'bg': '#3A2000', 'text': '#FDE68A'},
    'supply'      : {'color': '#06B6D4', 'accent': '#22D3EE', 'bg': '#042E33', 'text': '#CFFAFE'},
    'auditor'     : {'color': '#8B5CF6', 'accent': '#A78BFA', 'bg': '#221B42', 'text': '#DDD6FE'},
}

STATUS_COLORS = {
    'active': '#10B981',
    'busy'  : '#F59E0B',
    'idle'  : '#9CA3AF',
    'error' : '#EF4444'
}

def _fmt_pct(x: float) -> int:
    return max(0, min(int(round(x)), 100))

# ---------------------------------------------------------------------------
# Canonical agent catalog for details + status synthesis
# ---------------------------------------------------------------------------

AGENT_DETAILS = {
    'orchestrator': {
        'id': 'orchestrator',
        'name': 'Orchestrator',
        'role': 'Command Hub & Task Router',
        'status': 'active',
        'uptime': '99.8%',
        'icon': 'orchestrator.svg',
        'description': 'Central coordination, task distribution, and inter-agent protocol routing.',
        'capabilities': [
            'Incident intake and triage handoff',
            'Multi-agent workflow orchestration',
            'Priority routing and load balancing'
        ],
        'metrics': {
            'total_tasks_processed': 1547,
            'avg_response_time': '1.2s',
            'error_rate': 0.2,
            'active_tasks': 3,
            'load_percentage': 45
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Routed incident INC-2025-1030-047 to Sentinel'},
            {'time': _now(), 'action': 'Launched approval workflow AP-001 for Governor'},
            {'time': _now(), 'action': 'Aggregated dashboard metrics'}
        ],
        'knowledge_sources': ['Runbook: Incident Intake', 'Routing Matrix v2'],
        'policies_referenced': ['NIMS ICS-200', 'ISO 22301 Sec. 8.4']
    },
    'sentinel': {
        'id': 'sentinel',
        'name': 'Sentinel',
        'role': 'Risk Assessment & Triage',
        'status': 'active',
        'uptime': '99.7%',
        'icon': 'sentinel.svg',
        'description': 'Monitors alerts and computes risk, severity, and recommended containment.',
        'capabilities': [
            'Signal ingestion and anomaly detection',
            'Risk scoring with thresholds',
            'Escalation to Governor and Planner'
        ],
        'metrics': {
            'total_tasks_processed': 982,
            'avg_response_time': '2.1s',
            'error_rate': 0.1,
            'active_tasks': 2,
            'load_percentage': 32
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Flagged transformer overheat (95°C) as HIGH risk'},
            {'time': _now(), 'action': 'Recommended thermal assessment within 2 hours'}
        ],
        'knowledge_sources': ['OSHA 1910 Electrical', 'FEMA CPG-101'],
        'policies_referenced': ['SOP-SEN-101']
    },
    'governor': {
        'id': 'governor',
        'name': 'Governor',
        'role': 'XAI & Compliance Gatekeeper',
        'status': 'active',
        'uptime': '99.9%',
        'icon': 'governor.svg',
        'description': 'Validates policy compliance and produces explainable approval decisions.',
        'capabilities': [
            'XAI decision rationale',
            'Policy validation and guardrails',
            'Alternative options ranking'
        ],
        'metrics': {
            'total_approvals': 342,
            'avg_confidence': '87%',
            'error_rate': 0.0,
            'active_tasks': 1,
            'load_percentage': 18
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Approved emergency procurement AP-001 (85% confidence)'},
            {'time': _now(), 'action': 'Cited OSHA 1910 and FEMA CPG-101 for compliance'}
        ],
        'knowledge_sources': ['Policy G-102', 'ISO 22301 controls'],
        'policies_referenced': ['POL-G-102', 'CPG-101']
    },
    'planner': {
        'id': 'planner',
        'name': 'Planner',
        'role': 'Work Order Specialist',
        'status': 'busy',
        'uptime': '99.6%',
        'icon': 'planner.svg',
        'description': 'Generates stepwise work orders with hazards, prerequisites, and resources.',
        'capabilities': [
            'Template-based plan generation',
            'SOP grounding and sequencing',
            'Resource estimation'
        ],
        'metrics': {
            'work_orders_generated': 1156,
            'avg_response_time': '4.2s',
            'error_rate': 0.3,
            'active_tasks': 5,
            'load_percentage': 67
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Produced WO-2025-1030-047 for thermal assessment'},
            {'time': _now(), 'action': 'Attached hazard checklist and PPE requirements'}
        ],
        'knowledge_sources': ['SOP-TR-204', 'OSHA 1910 PPE'],
        'policies_referenced': ['SOP-TR-204']
    },
    'scheduler': {
        'id': 'scheduler',
        'name': 'Scheduler',
        'role': 'Crew & Equipment Manager',
        'status': 'busy',
        'uptime': '99.4%',
        'icon': 'scheduler.svg',
        'description': 'Assigns crews, books equipment, and meets SLA windows.',
        'capabilities': [
            'Shift and crew optimization',
            'Equipment reservation and staging',
            'SLA tracking and rebalancing'
        ],
        'metrics': {
            'assignments_made': 897,
            'avg_response_time': '2.8s',
            'error_rate': 0.5,
            'active_tasks': 4,
            'load_percentage': 55
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Assigned Crew Alpha to INC-2025-1030-047'},
            {'time': _now(), 'action': 'Reserved thermal camera kit for 14:00 UTC'}
        ],
        'knowledge_sources': ['SOP-SCH-204', 'Workforce matrix'],
        'policies_referenced': ['SOP-SCH-204']
    },
    'supply': {
        'id': 'supply',
        'name': 'Supply',
        'role': 'Inventory & Procurement',
        'status': 'active',
        'uptime': '99.2%',
        'icon': 'supply.svg',
        'description': 'Tracks inventory, vendor SLAs, and emergency procurement.',
        'capabilities': [
            'Stock verification and reorder',
            'Vendor availability and quotes',
            'Emergency procurement workflow'
        ],
        'metrics': {
            'po_processed': 624,
            'avg_response_time': '3.1s',
            'error_rate': 0.2,
            'active_tasks': 2,
            'load_percentage': 29
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Verified thermal camera availability (2 units)'},
            {'time': _now(), 'action': 'Raised purchase request PR-2025-1030-012'}
        ],
        'knowledge_sources': ['Approved vendors list', 'Procurement SOP'],
        'policies_referenced': ['SOP-SUP-302']
    },
    'auditor': {
        'id': 'auditor',
        'name': 'Auditor',
        'role': 'Compliance & Audit Trail',
        'status': 'active',
        'uptime': '99.9%',
        'icon': 'auditor.svg',
        'description': 'Builds immutable audit trails and reimbursement documentation.',
        'capabilities': [
            'Decision log compilation',
            'XAI explanation capture',
            'FEMA reimbursement packet assembly'
        ],
        'metrics': {
            'reports_generated': 299,
            'avg_response_time': '1.5s',
            'error_rate': 0.0,
            'active_tasks': 1,
            'load_percentage': 11
        },
        'recent_activities': [
            {'time': _now(), 'action': 'Exported daily compliance summary (247 events)'},
            {'time': _now(), 'action': 'Attached XAI rationale to approval AP-001'}
        ],
        'knowledge_sources': ['ISO 22301 audit guide', 'FEMA reimbursement checklist'],
        'policies_referenced': ['SOP-AUD-501']
    }
}

# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------

@agents_bp.route('/status', methods=['GET'])
def get_agent_status():
    """
    Live status of all agents with theming for UI badges and cards.
    """
    try:
        rows = []
        for k, v in AGENT_DETAILS.items():
            t = AGENT_THEME.get(k, {})
            m = v.get('metrics', {})
            rows.append({
                'id': v['id'],
                'name': v['name'],
                'role': v['role'],
                'status': v['status'],                # active | busy | idle | error
                'status_color': STATUS_COLORS.get(v['status'], '#9CA3AF'),
                'theme': t,                            # {color, accent, bg, text}
                'icon': v['icon'],
                'summary': v['description'],
                'active_tasks': m.get('active_tasks', 0),
                'load_percentage': _fmt_pct(m.get('load_percentage', 0)),
                'last_activity': _now()
            })

        payload = {
            'success': True,
            'data': rows,
            'timestamp': _now(),
            'total_agents': len(rows)
        }
        return jsonify(payload), 200

    except Exception as e:
        logger.exception("Error fetching agent status")
        return jsonify({'success': False, 'error': 'Failed to fetch agent status', 'message': str(e)}), 500

# ---------------------------------------------------------------------------
# Details
# ---------------------------------------------------------------------------

@agents_bp.route('/<agent_name>/details', methods=['GET'])
def get_agent_details(agent_name):
    """
    Rich details for a specific agent including capabilities, metrics, and sources.
    """
    try:
        agent = AGENT_DETAILS.get(agent_name.lower())
        if not agent:
            return jsonify({'success': False, 'error': 'Agent not found', 'message': f'No agent with name: {agent_name}'}), 404

        theme = AGENT_THEME.get(agent_name.lower(), {})
        detail = {
            **agent,
            'theme': theme,
            'status_color': STATUS_COLORS.get(agent['status'], '#9CA3AF'),
            'timestamp': _now()
        }
        return jsonify({'success': True, 'data': detail}), 200

    except Exception as e:
        logger.exception("Error fetching agent details")
        return jsonify({'success': False, 'error': 'Failed to fetch agent details', 'message': str(e)}), 500

# ---------------------------------------------------------------------------
# Network
# ---------------------------------------------------------------------------

@agents_bp.route('/network', methods=['GET'])
def get_agent_network():
    """
    D3 force-directed network data with colors derived from AGENT_THEME.
    """
    try:
        # Node sizing influenced by nominal activity (load_percentage)
        nodes = []
        for key, v in AGENT_DETAILS.items():
            m = v.get('metrics', {})
            size = 24 + int(_fmt_pct(m.get('load_percentage', 0)) * 0.2)  # 24..44
            nodes.append({
                'id': v['id'],
                'name': v['name'],
                'group': v['role'],
                'size': size,
                'color': AGENT_THEME[key]['color'],
                'accent': AGENT_THEME[key]['accent']
            })

        # Communication links (kept close to your existing topology)
        links = [
            {'source': 'orchestrator', 'target': 'sentinel',  'value': 25, 'type': 'incident_routing'},
            {'source': 'orchestrator', 'target': 'governor',  'value': 18, 'type': 'approval_request'},
            {'source': 'orchestrator', 'target': 'planner',   'value': 22, 'type': 'work_order_request'},
            {'source': 'orchestrator', 'target': 'scheduler', 'value': 20, 'type': 'scheduling_request'},
            {'source': 'orchestrator', 'target': 'supply',    'value': 15, 'type': 'resource_query'},
            {'source': 'orchestrator', 'target': 'auditor',   'value': 12, 'type': 'audit_log'},

            {'source': 'sentinel',  'target': 'governor',  'value': 10, 'type': 'risk_escalation'},
            {'source': 'governor',  'target': 'planner',   'value': 8,  'type': 'approved_action'},
            {'source': 'planner',   'target': 'scheduler', 'value': 15, 'type': 'crew_assignment'},
            {'source': 'planner',   'target': 'supply',    'value': 12, 'type': 'material_request'},
            {'source': 'scheduler', 'target': 'supply',    'value': 7,  'type': 'equipment_reservation'},

            {'source': 'sentinel',  'target': 'auditor',   'value': 5,  'type': 'triage_log'},
            {'source': 'governor',  'target': 'auditor',   'value': 9,  'type': 'decision_log'},
            {'source': 'planner',   'target': 'auditor',   'value': 6,  'type': 'work_order_log'},
            {'source': 'scheduler', 'target': 'auditor',   'value': 4,  'type': 'schedule_log'},
            {'source': 'supply',    'target': 'auditor',   'value': 3,  'type': 'procurement_log'}
        ]

        return jsonify({
            'success': True,
            'data': {
                'nodes': nodes,
                'links': links
            },
            'metadata': {
                'total_nodes': len(nodes),
                'total_links': len(links),
                'timestamp': _now()
            }
        }), 200

    except Exception as e:
        logger.exception("Error generating agent network")
        return jsonify({'success': False, 'error': 'Failed to generate network graph', 'message': str(e)}), 500

# ---------------------------------------------------------------------------
# Aggregate metrics
# ---------------------------------------------------------------------------

@agents_bp.route('/metrics', methods=['GET'])
def get_agent_metrics():
    """
    Aggregate performance metrics with agent breakdown for charts.
    """
    try:
        totals = {
            'total_agents': len(AGENT_DETAILS),
            'total_tasks_processed': 0,
            'avg_system_load': 0.0
        }

        breakdown = []
        loads = []
        for key, v in AGENT_DETAILS.items():
            m = v.get('metrics', {})
            loads.append(m.get('load_percentage', 0))
            totals['total_tasks_processed'] += (
                m.get('total_tasks_processed', 0) +
                m.get('work_orders_generated', 0) +
                m.get('assignments_made', 0) +
                m.get('po_processed', 0) +
                m.get('reports_generated', 0)
            )
            breakdown.append({
                'agent': v['id'],
                'tasks': (
                    m.get('total_tasks_processed', 0) or
                    m.get('work_orders_generated', 0) or
                    m.get('assignments_made', 0) or
                    m.get('po_processed', 0) or
                    m.get('reports_generated', 0)
                ),
                'avg_time': m.get('avg_response_time', '—'),
                'error_rate': m.get('error_rate', 0.0),
                'load_percentage': _fmt_pct(m.get('load_percentage', 0)),
                'color': AGENT_THEME[key]['color']
            })

        totals['avg_system_load'] = round(sum(loads) / max(1, len(loads)), 1)

        metrics = {
            **totals,
            'agent_breakdown': breakdown,
            'timestamp': _now()
        }
        return jsonify({'success': True, 'data': metrics}), 200

    except Exception as e:
        logger.exception("Error fetching agent metrics")
        return jsonify({'success': False, 'error': 'Failed to fetch metrics', 'message': str(e)}), 500
