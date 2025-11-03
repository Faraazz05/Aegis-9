# api/audit.py
"""
AEGIS-9 Audit API

REST endpoints for compliance logging, audit trail generation, and reporting
(Auditor agent domain). Implements immutable event logging with XAI explainability,
FEMA reimbursement documentation, and ISO 22301 compliance.

Primary Agent: Auditor
Related Agents: All agents (create audit entries)

Implements watsonx Orchestrate Tools:
- Tool 39: Compliance Report Generator
- Tool 41: Audit Log Exporter

Author: AEGIS-9 Development Team
Version: 1.1.0
"""

import logging
import json
import csv
import io
from io import StringIO
from typing import Dict, Any, List
from datetime import datetime
from flask import Blueprint, request, jsonify, Response

from database import db
from models.audit_log import AuditLog, AgentType, ActionType, ResourceType
from models.incident import Incident
from models.work_order import WorkOrder

logger = logging.getLogger(__name__)

# Try to import reportlab for PDF export
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER, landscape
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    REPORTLAB_AVAILABLE = True
except Exception as _pdf_err:
    REPORTLAB_AVAILABLE = False

# Create blueprint (add url_prefix here or at app registration)
bp = Blueprint('audit', __name__)

# ============================================================================
# AUDIT LOG CREATION ENDPOINTS
# ============================================================================

@bp.route('/log', methods=['POST'])
def create_audit_log():
    """
    Record audit log entry (called by all agents).

    POST /api/v1/audit/log
    """
    try:
        data = request.get_json() or {}
        # Validate required fields
        required_fields = ['agent_name', 'action_type', 'action_description', 'resource_type']
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({'success': False, 'error': f"Missing fields: {', '.join(missing)}"}), 400

        # Enum parsing
        try:
            agent_name = AgentType(data['agent_name'])
            action_type = ActionType(data['action_type'])
            resource_type = ResourceType(data['resource_type'])
        except ValueError as e:
            return jsonify({'success': False, 'error': f'Invalid enum value: {str(e)}'}), 400

        audit_log = AuditLog(
            agent_name=agent_name,
            action_type=action_type,
            action_description=data['action_description'],
            resource_type=resource_type,
            resource_id=data.get('resource_id'),
            resource_name=data.get('resource_name'),
            incident_id=data.get('incident_id'),
            work_order_id=data.get('work_order_id'),
            decision_rationale=data.get('decision_rationale'),
            decision_confidence=data.get('decision_confidence'),
            key_factors=data.get('key_factors'),
            sop_references=data.get('sop_references', []),
            compliance_standards=data.get('compliance_standards'),
            compliance_check_result=data.get('compliance_check_result', True),
            cost_impact=data.get('cost_impact'),
            fema_eligible=data.get('fema_eligible'),
            user_id=data.get('user_id'),
            notes=data.get('notes')
        )

        db.session.add(audit_log)
        db.session.commit()
        logger.info("Audit log created: %s", audit_log.audit_id)

        return jsonify({'success': True, 'audit_log': audit_log.to_dict()}), 201

    except Exception as e:
        db.session.rollback()
        logger.error("Error creating audit log: %s", e, exc_info=True)
        return jsonify({'success': False, 'error': 'Internal server error'}), 500


# ============================================================================
# AUDIT TRAIL QUERY ENDPOINTS
# ============================================================================

@bp.route('/report/<incident_id>', methods=['GET'])
def get_audit_report_for_incident(incident_id: str):
    """
    Generate complete audit trail for incident.

    GET /api/v1/audit/report/{incident_id}
    Optional query: ?include_work_orders=true|false&format=json|csv|pdf
    """
    try:
        include_work_orders = request.args.get('include_work_orders', 'true').lower() == 'true'
        output_format = request.args.get('format', 'json').lower()

        incident = Incident.query.get(incident_id)
        if not incident:
            return jsonify({'success': False, 'error': 'Incident not found'}), 404

        query = AuditLog.query.filter_by(incident_id=incident_id)
        if include_work_orders:
            wo_ids = [str(wo.id) for wo in WorkOrder.query.filter_by(incident_id=incident_id).all()]
            if wo_ids:
                query = AuditLog.query.filter(
                    db.or_(
                        AuditLog.incident_id == incident_id,
                        AuditLog.work_order_id.in_(wo_ids)
                    )
                )

        audit_logs = query.order_by(AuditLog.timestamp.asc()).all()

        summary = _generate_audit_summary(audit_logs)
        if audit_logs:
            start_time = audit_logs[0].timestamp
            end_time = audit_logs[-1].timestamp
            duration = round((end_time - start_time).total_seconds() / 3600, 2)
            time_span = {'start': start_time.isoformat(), 'end': end_time.isoformat(), 'duration_hours': duration}
        else:
            time_span = None

        result = {
            'success': True,
            'incident_id': incident_id,
            'incident_number': incident.incident_number,
            'audit_trail': [log.to_dict() for log in audit_logs],
            'total_events': len(audit_logs),
            'time_span': time_span,
            'summary': summary
        }

        if output_format == 'csv':
            return _export_audit_trail_csv(result)
        if output_format == 'pdf':
            return _export_audit_trail_pdf(result)
        return jsonify(result), 200

    except Exception as e:
        logger.error("Error generating audit report: %s", e, exc_info=True)
        return jsonify({'success': False, 'error': 'Internal server error'}), 500


@bp.route('/logs', methods=['GET'])
def query_audit_logs():
    """
    Query audit logs with filtering.

    GET /api/v1/audit/logs
    """
    try:
        query = AuditLog.query

        agent_name = request.args.get('agent_name')
        if agent_name:
            query = query.filter_by(agent_name=AgentType(agent_name))

        action_type = request.args.get('action_type')
        if action_type:
            query = query.filter_by(action_type=ActionType(action_type))

        resource_type = request.args.get('resource_type')
        if resource_type:
            query = query.filter_by(resource_type=ResourceType(resource_type))

        start_date = request.args.get('start_date')
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            query = query.filter(AuditLog.timestamp >= start_dt)

        end_date = request.args.get('end_date')
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            query = query.filter(AuditLog.timestamp <= end_dt)

        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))

        logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset).all()

        return jsonify({
            'success': True,
            'logs': [log.to_dict() for log in logs],
            'total': len(logs),
            'limit': limit,
            'offset': offset
        }), 200

    except Exception as e:
        logger.error("Error querying audit logs: %s", e, exc_info=True)
        return jsonify({'success': False, 'error': 'Internal server error'}), 500


# ============================================================================
# COMPLIANCE REPORTING (Tool 39)
# ============================================================================

@bp.route('/compliance-report', methods=['POST'])
def generate_compliance_report():
    """
    Generate compliance summary report.

    POST /api/v1/audit/compliance-report
    """
    try:
        data = request.get_json() or {}
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        if not start_date_str or not end_date_str:
            return jsonify({'success': False, 'error': 'start_date and end_date are required'}), 400

        start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
        standards = data.get('standards')
        include_fema_costs = data.get('include_fema_costs', True)

        logs = AuditLog.query.filter(
            AuditLog.timestamp >= start_date,
            AuditLog.timestamp <= end_date
        ).all()

        report = _generate_compliance_report(logs, start_date, end_date, standards, include_fema_costs)

        logger.info("Compliance report generated: %d events", len(logs))
        return jsonify({'success': True, 'report': report}), 200

    except Exception as e:
        logger.error("Error generating compliance report: %s", e, exc_info=True)
        return jsonify({'success': False, 'error': 'Internal server error'}), 500


# ============================================================================
# AUDIT LOG EXPORT (Tool 41)
# ============================================================================

@bp.route('/export', methods=['GET'])
def export_audit_logs():
    """
    Export audit logs in various formats.

    GET /api/v1/audit/export?format=csv|json|ndjson|pdf
    """
    try:
        output_format = request.args.get('format', 'csv').lower()

        query = AuditLog.query

        start_date = request.args.get('start_date')
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            query = query.filter(AuditLog.timestamp >= start_dt)

        end_date = request.args.get('end_date')
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            query = query.filter(AuditLog.timestamp <= end_dt)

        incident_id = request.args.get('incident_id')
        if incident_id:
            query = query.filter_by(incident_id=incident_id)

        agent_name = request.args.get('agent_name')
        if agent_name:
            query = query.filter_by(agent_name=AgentType(agent_name))

        logs = query.order_by(AuditLog.timestamp.asc()).all()
        logger.info("Exporting %d audit logs as %s", len(logs), output_format)

        if output_format == 'csv':
            return _export_as_csv(logs)
        if output_format == 'ndjson':
            return _export_as_ndjson(logs)
        if output_format == 'pdf':
            return _export_as_pdf(logs, filename='audit_logs.pdf')
        return _export_as_json(logs)

    except Exception as e:
        logger.error("Error exporting audit logs: %s", e, exc_info=True)
        return jsonify({'success': False, 'error': 'Internal server error'}), 500


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _generate_audit_summary(logs: List[AuditLog]) -> Dict[str, Any]:
    """Generate summary statistics from audit logs."""
    if not logs:
        return {}

    agents = sorted(list(set(log.agent_name.value for log in logs)))
    actions_by_type: Dict[str, int] = {}
    for log in logs:
        key = log.action_type.value
        actions_by_type[key] = actions_by_type.get(key, 0) + 1

    total_cost = sum((log.cost_impact or 0) for log in logs)
    fema_eligible_cost = sum((log.cost_impact or 0) for log in logs if log.fema_eligible)
    compliant_count = sum(1 for log in logs if log.compliance_check_result)
    compliance_rate = (compliant_count / len(logs) * 100) if logs else 0.0

    return {
        'agents_involved': agents,
        'actions_by_type': actions_by_type,
        'total_cost': round(total_cost, 2),
        'fema_eligible_cost': round(fema_eligible_cost, 2),
        'compliance_rate': round(compliance_rate, 2)
    }


def _generate_compliance_report(
    logs: List[AuditLog],
    start_date: datetime,
    end_date: datetime,
    standards: List[str] | None,
    include_fema: bool
) -> Dict[str, Any]:
    """Generate detailed compliance report."""
    duration = (end_date - start_date).days
    period = {'start': start_date.isoformat(), 'end': end_date.isoformat(), 'duration_days': duration}

    compliant = sum(1 for log in logs if log.compliance_check_result)
    compliance_summary = {
        'total_events': len(logs),
        'compliant_events': compliant,
        'non_compliant_events': len(logs) - compliant,
        'compliance_rate': round((compliant / len(logs)) * 100, 2) if logs else 0
    }

    by_standard: Dict[str, Any] = {}
    if standards:
        for std in standards:
            std_logs = [l for l in logs if l.compliance_standards and std in l.compliance_standards]
            if std_logs:
                std_compliant = sum(1 for l in std_logs if l.compliance_check_result)
                by_standard[std] = {
                    'total': len(std_logs),
                    'compliant': std_compliant,
                    'rate': round((std_compliant / len(std_logs)) * 100, 2)
                }

    by_agent: Dict[str, Any] = {}
    for l in logs:
        a = l.agent_name.value
        if a not in by_agent:
            by_agent[a] = {'events': 0, 'compliant': 0}
        by_agent[a]['events'] += 1
        if l.compliance_check_result:
            by_agent[a]['compliant'] += 1
    for a in by_agent:
        total = by_agent[a]['events']
        by_agent[a]['compliance_rate'] = round((by_agent[a]['compliant'] / total) * 100, 2) if total else 0

    fema_costs = None
    if include_fema:
        total_exp = sum((l.cost_impact or 0) for l in logs)
        fema_eligible = sum((l.cost_impact or 0) for l in logs if l.fema_eligible)
        fema_costs = {
            'total_expenditure': round(total_exp, 2),
            'fema_eligible': round(fema_eligible, 2),
            'eligibility_rate': round((fema_eligible / total_exp) * 100, 2) if total_exp > 0 else 0
        }

    with_sop = sum(1 for l in logs if l.sop_references)
    sop_coverage = {
        'events_with_sop_citations': with_sop,
        'coverage_rate': round((with_sop / len(logs)) * 100, 2) if logs else 0
    }

    violations = [{
        'audit_id': l.audit_id,
        'agent_name': l.agent_name.value,
        'action_type': l.action_type.value,
        'timestamp': l.timestamp.isoformat(),
        'notes': l.notes
    } for l in logs if not l.compliance_check_result]

    return {
        'period': period,
        'compliance_summary': compliance_summary,
        'by_standard': by_standard,
        'by_agent': by_agent,
        'fema_costs': fema_costs,
        'sop_coverage': sop_coverage,
        'violations': violations
    }


# ----------------------- EXPORT HELPERS (CSV/JSON/NDJSON/PDF) ----------------

def _export_as_csv(logs: List[AuditLog]) -> Response:
    """Export audit logs as CSV."""
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Audit ID', 'Timestamp', 'Agent', 'Action Type', 'Action Description',
        'Resource Type', 'Resource ID', 'Incident ID', 'Work Order ID',
        'Decision Rationale', 'Confidence', 'SOP References',
        'Compliance Result', 'Cost Impact', 'FEMA Eligible'
    ])
    for log in logs:
        writer.writerow([
            log.audit_id,
            log.timestamp.isoformat(),
            log.agent_name.value,
            log.action_type.value,
            log.action_description,
            log.resource_type.value,
            log.resource_id,
            log.incident_id,
            log.work_order_id,
            (log.decision_rationale or ''),
            (log.decision_confidence if log.decision_confidence is not None else ''),
            json.dumps(log.sop_references) if log.sop_references else '',
            'Yes' if log.compliance_check_result else 'No',
            (log.cost_impact if log.cost_impact is not None else ''),
            'Yes' if log.fema_eligible else 'No'
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=audit_log.csv'}
    )


def _export_as_json(logs: List[AuditLog]) -> Response:
    """Export audit logs as JSON (array)."""
    data = [log.to_dict() for log in logs]
    return Response(
        json.dumps(data, indent=2),
        mimetype='application/json',
        headers={'Content-Disposition': 'attachment; filename=audit_log.json'}
    )


def _export_as_ndjson(logs: List[AuditLog]) -> Response:
    """Export audit logs as newline-delimited JSON."""
    # application/x-ndjson is the correct content type for NDJSON
    # See: RFC practices and common usage in bulk/streaming APIs
    lines = [json.dumps(log.to_dict()) for log in logs]
    body = '\n'.join(lines) + ('\n' if lines else '')
    return Response(
        body,
        mimetype='application/x-ndjson',
        headers={'Content-Disposition': 'attachment; filename=audit_log.ndjson'}
    )


def _export_as_pdf(logs: List[AuditLog], filename: str = 'audit_logs.pdf') -> Response:
    """Export audit logs as a simple tabular PDF using ReportLab."""
    if not REPORTLAB_AVAILABLE:
        return jsonify({
            'success': False,
            'error': 'PDF export requires reportlab. Install with: pip install reportlab'
        }), 501

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(LETTER), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24)
    styles = getSampleStyleSheet()
    elements: List[Any] = []

    title = Paragraph("AEGIS-9 Audit Log Export", styles['Title'])
    timestamp = Paragraph(datetime.utcnow().strftime("Generated UTC: %Y-%m-%d %H:%M:%S"), styles['Normal'])
    elements.extend([title, Spacer(1, 0.2 * inch), timestamp, Spacer(1, 0.3 * inch)])

    # Table data
    header = [
        'Audit ID', 'Timestamp', 'Agent', 'Action', 'Description',
        'Res Type', 'Res ID', 'Incident', 'WO',
        'Compliance', 'Cost', 'FEMA'
    ]
    rows = [header]
    for l in logs:
        rows.append([
            l.audit_id,
            l.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            l.agent_name.value,
            l.action_type.value,
            (l.action_description or '')[:120],
            l.resource_type.value,
            (l.resource_id or ''),
            (l.incident_id or ''),
            (l.work_order_id or ''),
            'Yes' if l.compliance_check_result else 'No',
            (f"{l.cost_impact:.2f}" if isinstance(l.cost_impact, (int, float)) else ''),
            'Yes' if l.fema_eligible else 'No'
        ])

    table = Table(rows, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f62fe')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#dde1e6')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f4f4')]),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(table)

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    return Response(
        pdf,
        mimetype='application/pdf',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


def _export_audit_trail_csv(result: Dict[str, Any]) -> Response:
    """Export incident audit trail report as CSV."""
    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(['Incident:', result.get('incident_number', '')])
    writer.writerow(['Total Events:', result.get('total_events', 0)])
    if result.get('time_span'):
        ts = result['time_span']
        writer.writerow(['Start:', ts.get('start', ''), 'End:', ts.get('end', ''), 'Hours:', ts.get('duration_hours', 0)])
    writer.writerow([])

    writer.writerow(['Timestamp', 'Agent', 'Action', 'Description', 'Compliance'])
    for log in result.get('audit_trail', []):
        writer.writerow([
            log.get('timestamp', ''),
            log.get('agent_name', ''),
            log.get('action_type', ''),
            (log.get('action_description') or '')[:160],
            'Yes' if log.get('compliance_check_result') else 'No'
        ])

    output.seek(0)
    inc = result.get("incident_number", "incident")
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename=audit_trail_{inc}.csv'}
    )


def _export_audit_trail_pdf(result: Dict[str, Any]) -> Response:
    """Export incident audit trail as PDF."""
    if not REPORTLAB_AVAILABLE:
        return jsonify({
            'success': False,
            'error': 'PDF export requires reportlab. Install with: pip install reportlab'
        }), 501

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=LETTER, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    elements: List[Any] = []

    title = Paragraph(f"Incident Audit Report — {result.get('incident_number', '')}", styles['Title'])
    meta = Paragraph(
        f"Events: {result.get('total_events', 0)} | "
        f"Span: {((result.get('time_span') or {}).get('start') or '--')} → "
        f"{((result.get('time_span') or {}).get('end') or '--')} "
        f"({((result.get('time_span') or {}).get('duration_hours') or 0)} h)",
        styles['Normal']
    )
    elements.extend([title, Spacer(1, 0.15 * inch), meta, Spacer(1, 0.25 * inch)])

    header = ['Timestamp', 'Agent', 'Action', 'Description', 'Compliance']
    rows = [header]
    for log in result.get('audit_trail', []):
        rows.append([
            log.get('timestamp', '')[:19].replace('T', ' '),
            log.get('agent_name', ''),
            log.get('action_type', ''),
            (log.get('action_description') or '')[:140],
            'Yes' if log.get('compliance_check_result') else 'No'
        ])

    table = Table(rows, repeatRows=1, colWidths=[1.5*inch, 1.0*inch, 1.4*inch, 3.3*inch, 0.9*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f62fe')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#dde1e6')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f4f4')]),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(table)

    # Summary block if present
    summary = result.get('summary') or {}
    if summary:
        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph("Summary", styles['Heading2']))
        elements.append(Paragraph(
            f"Compliance: {summary.get('compliance_rate', 0)}% | "
            f"Total Cost: {summary.get('total_cost', 0)} | "
            f"FEMA-Eligible: {summary.get('fema_eligible_cost', 0)}",
            styles['Normal']
        ))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    inc = result.get("incident_number", "incident")
    return Response(
        pdf,
        mimetype='application/pdf',
        headers={'Content-Disposition': f'attachment; filename=audit_trail_{inc}.pdf'}
    )


# Export blueprint
__all__ = ['bp']
