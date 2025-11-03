# backend/services/watsonx_callbacks.py
"""
AEGIS-9 watsonx Callback Handlers (no broadcast_service dependency)

- Registers 7 webhooks for Sentinel, Governor, Planner, Scheduler,
  Orchestrator, Supply, and Auditor agents.
- Updates the database using SQLAlchemy models.
- Emits real-time events directly via Socket.IO (current_app.socketio.emit).
- All imports are resilient so routes always register.

Author: AEGIS-9 Development Team
Version: 2.1.0
"""

import logging
from datetime import datetime
from functools import wraps
from typing import Any, Dict, Iterable

from flask import request, jsonify, current_app
from database import db
from models.incident import (
    Incident,
    IncidentStatus,
    IncidentSeverity,
    IncidentPriority,
)
from models.work_order import WorkOrder, WorkOrderStatus
from models.crew import Crew

logger = logging.getLogger(__name__)


# ========== Utilities ==========

def _get_socketio():
    """Return Socket.IO instance if attached to the Flask app."""
    return getattr(current_app, "socketio", None)


def _emit(event: str, payload: Dict[str, Any], namespace: str = "/", room: str | None = None) -> None:
    """Safe Socket.IO emit that never raises in handlers."""
    try:
        sio = _get_socketio()
        if sio:
            sio.emit(event, payload, namespace=namespace, to=room)
    except Exception as ex:
        logger.error("Socket.IO emit failed (%s): %s", event, ex)


def _to_dict(obj: Any) -> Dict[str, Any]:
    """Best-effort serializer for SQLAlchemy models."""
    try:
        if hasattr(obj, "to_dict"):
            return obj.to_dict()  # type: ignore
        # Fallback: strip SA state
        data = {
            k: v
            for k, v in getattr(obj, "__dict__", {}).items()
            if not k.startswith("_sa_") and not k.startswith("_")
        }
        # Convert Enums to values if present
        for k, v in list(data.items()):
            if hasattr(v, "value"):
                data[k] = v.value
        return data
    except Exception as e:
        logger.warning("to_dict fallback failed: %s", e)
        return {"id": getattr(obj, "id", None)}


def _set_if_has(obj: Any, field: str, value: Any) -> None:
    if hasattr(obj, field):
        setattr(obj, field, value)


# ========== Auth (lightweight placeholder) ==========

def verify_watsonx_signature(f):
    """Log-only signature check; replace with real HMAC if needed."""
    @wraps(f)
    def wrapped(*args, **kwargs):
        sig = request.headers.get("X-Watsonx-Signature", "")
        if not sig:
            logger.debug("watsonx callback without signature header")
        return f(*args, **kwargs)
    return wrapped


# ========== Callbacks ==========

@verify_watsonx_signature
def handle_sentinel_incident_detected(data: Dict[str, Any]) -> tuple:
    """Sentinel → new incident detected."""
    try:
        inc = data.get("incident", {}) or {}
        incident = Incident(
            incident_number=inc.get("incident_number", f"INC-{datetime.utcnow():%Y%m%d%H%M%S}"),
            incident_type=inc.get("type", "OTHER"),
            status=IncidentStatus.NEW,
            severity=IncidentSeverity[(inc.get("severity", "ROUTINE") or "ROUTINE").upper()],
            priority=IncidentPriority.MEDIUM,
            title=inc.get("title", "Alert"),
            description=inc.get("description", ""),
            location=inc.get("location", ""),
            latitude=inc.get("latitude"),
            longitude=inc.get("longitude"),
            affected_population=inc.get("affected_population", 0),
            source="sentinel_agent",
            created_by="sentinel",
        )
        db.session.add(incident)
        db.session.commit()

        _emit("incident.created", {"incident": _to_dict(incident)})

        return {
            "success": True,
            "incident_id": str(getattr(incident, "id", "")),
            "incident_number": incident.incident_number,
            "status": "created",
            "message": f"Incident {incident.incident_number} created by Sentinel",
        }, 200
    except Exception as e:
        logger.error("Sentinel callback error: %s", e)
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_governor_approval(data: Dict[str, Any]) -> tuple:
    """Governor → approve/deny incident."""
    try:
        incident_id = data.get("incident_id")
        decision = (data.get("decision") or "pending").lower()
        rationale = data.get("rationale", "")

        incident = Incident.query.get(incident_id)
        if not incident:
            return {"success": False, "error": "Incident not found"}, 404

        if decision == "approved":
            incident.status = IncidentStatus.APPROVED
            _set_if_has(incident, "approved_by", "governor_agent")
            db.session.commit()
            _emit("incident.approved", {"incident": _to_dict(incident), "approved_by": "governor_agent"})
        elif decision == "denied":
            incident.status = IncidentStatus.DENIED
            _set_if_has(incident, "denied_by", "governor_agent")
            db.session.commit()
            _emit("incident.denied", {"incident": _to_dict(incident), "denied_by": "governor_agent"})
        else:
            return {"success": False, "error": "Unknown decision"}, 400

        return {"success": True, "incident_id": str(getattr(incident, "id", "")), "decision": decision}, 200
    except Exception as e:
        logger.error("Governor callback error: %s", e)
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_planner_work_orders(data: Dict[str, Any]) -> tuple:
    """Planner → create work orders for an incident."""
    try:
        incident_id = data.get("incident_id")
        incident = Incident.query.get(incident_id)
        if not incident:
            return {"success": False, "error": "Incident not found"}, 404

        items = data.get("work_orders", []) or []
        created: list[WorkOrder] = []
        for wo in items:
            w = WorkOrder(
                incident_id=incident_id,
                title=wo.get("title"),
                description=wo.get("description", ""),
                work_order_type=wo.get("type", "emergency"),
                priority=wo.get("priority", "medium"),
                location=wo.get("location", incident.location),
                estimated_duration=wo.get("estimated_duration", 120),
                steps=wo.get("steps", []),
                resources_needed=wo.get("resources_needed", {}),
                safety_checklist=wo.get("safety_checklist", {}),
                verification_checklist=wo.get("verification_checklist", []),
                sop_references=wo.get("sop_references", []),
                status=WorkOrderStatus.PENDING_APPROVAL,
                created_by="planner_agent",
            )
            if hasattr(w, "calculate_sla_target"):
                w.calculate_sla_target()
            db.session.add(w)
            created.append(w)

        # Move incident to TRIAGED once WOs exist
        if created:
            incident.status = IncidentStatus.TRIAGED
        db.session.commit()

        for w in created:
            _emit("workorder.created", {"work_order": _to_dict(w)})

        return {"success": True, "incident_id": incident_id, "work_orders_created": len(created)}, 200
    except Exception as e:
        logger.error("Planner callback error: %s", e)
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_scheduler_assignments(data: Dict[str, Any]) -> tuple:
    """Scheduler → assign crews to work orders."""
    try:
        assignments = data.get("assignments", []) or []
        processed = 0

        for a in assignments:
            wo_id = a.get("work_order_id")
            crew_id = a.get("crew_id")
            scheduled_start = a.get("scheduled_start")

            wo = WorkOrder.query.get(wo_id)
            crew = Crew.query.get(crew_id)
            if not wo or not crew:
                continue

            # Prefer model method if it exists
            if hasattr(wo, "assign_crew"):
                wo.assign_crew(crew_id, assigned_by="scheduler_agent")  # type: ignore
            else:
                _set_if_has(wo, "assigned_crew_id", crew_id)
                _set_if_has(wo, "assigned_by", "scheduler_agent")
                _set_if_has(wo, "status", WorkOrderStatus.ASSIGNED)

            _set_if_has(wo, "scheduled_start", scheduled_start)
            processed += 1

        if processed:
            db.session.commit()

        # Emit per assignment after commit
        for a in assignments:
            _emit("workorder.assigned", {"work_order_id": a.get("work_order_id"), "crew_id": a.get("crew_id")})

        return {"success": True, "assignments_processed": processed}, 200
    except Exception as e:
        logger.error("Scheduler callback error: %s", e)
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_orchestrator_workflow(data: Dict[str, Any]) -> tuple:
    """Orchestrator → workflow status updates."""
    try:
        incident_id = data.get("incident_id")
        status = data.get("status", "in_progress")

        incident = Incident.query.get(incident_id)
        if not incident:
            return {"success": False, "error": "Incident not found"}, 404

        if status == "in_progress":
            incident.status = IncidentStatus.IN_PROGRESS
        elif status == "completed":
            incident.status = IncidentStatus.RESOLVED
        db.session.commit()

        _emit("workflow.status", {"incident_id": incident_id, "status": status})

        return {"success": True, "incident_id": incident_id, "workflow_status": status}, 200
    except Exception as e:
        logger.error("Orchestrator callback error: %s", e)
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_supply_inventory_update(data: Dict[str, Any]) -> tuple:
    """Supply → inventory/vendor updates (stub for now)."""
    try:
        # Your inventory logic would go here in the future
        _emit("supply.inventory_updated", {"payload": data})
        return {"success": True, "message": "Inventory update recorded"}, 200
    except Exception as e:
        logger.error("Supply callback error: %s", e)
        return {"success": False, "error": str(e)}, 500


@verify_watsonx_signature
def handle_auditor_compliance_log(data: Dict[str, Any]) -> tuple:
    """Auditor → compliance logging (stub for now)."""
    try:
        # Your audit trail persistence would go here in the future
        _emit("auditor.compliance", {"payload": data})
        return {"success": True, "message": "Compliance log recorded"}, 200
    except Exception as e:
        logger.error("Auditor callback error: %s", e)
        return {"success": False, "error": str(e)}, 500


# ========== Route registration ==========

def register_watsonx_callbacks(app):
    """Register all watsonx callback routes with Flask app."""
    @app.post("/webhooks/watsonx/sentinel")
    def webhook_sentinel():
        return handle_sentinel_incident_detected(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/governor")
    def webhook_governor():
        return handle_governor_approval(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/planner")
    def webhook_planner():
        return handle_planner_work_orders(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/scheduler")
    def webhook_scheduler():
        return handle_scheduler_assignments(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/orchestrator")
    def webhook_orchestrator():
        return handle_orchestrator_workflow(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/supply")
    def webhook_supply():
        return handle_supply_inventory_update(request.get_json(silent=True) or {})

    @app.post("/webhooks/watsonx/auditor")
    def webhook_auditor():
        return handle_auditor_compliance_log(request.get_json(silent=True) or {})

    logger.info("Registered 7 watsonx callback webhooks")

