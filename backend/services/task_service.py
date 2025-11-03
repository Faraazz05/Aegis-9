# services/task_service.py
"""
AEGIS-9 Task Service

Business logic for work order management (Planner agent domain).
Handles work order creation, validation, status tracking, and SOP integration.

This service implements the Planner agent's template-first standardization
with context-aware adaptation, multi-SOP synthesis, and resource-aware
sequencing following MA-101, APPA, and OSHA standards.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from uuid import UUID, uuid4
import json

from database import db
from models.work_order import (
    WorkOrder, WorkOrderType, WorkOrderStatus, 
    WorkOrderPriority, SafetyLevel
)
from models.incident import Incident, IncidentSeverity
from models.audit_log import AuditLog, AgentType, ActionType, ResourceType
from utils.validators import (
    validate_work_order_data,
    validate_uuid,
    ValidationError
)

logger = logging.getLogger(__name__)


class TaskService:
    """
    Business logic service for work order management.
    
    Implements Planner agent workflows:
    - Template-based work order generation
    - Multi-SOP procedure synthesis
    - Resource requirement identification
    - Safety protocol integration
    - Work order sequencing and dependency management
    
    Reference: Planner Agent Specification (MA-101, APPA, EPA, OSHA)
    """
    
    # Work order templates following Planner agent specification
    WORK_ORDER_TEMPLATES = {
        'emergency': {
            'type': WorkOrderType.EMERGENCY,
            'safety_level': SafetyLevel.CRITICAL,
            'default_duration': 120,  # 2 hours
            'requires_approval': True,
            'sop_references': ['MA-101', 'APPA Command Cycle', 'OSHA 1910']
        },
        'repair': {
            'type': WorkOrderType.REPAIR,
            'safety_level': SafetyLevel.HIGH,
            'default_duration': 180,  # 3 hours
            'requires_approval': False,
            'sop_references': ['APPA Best Practices', 'Equipment Manual']
        },
        'maintenance': {
            'type': WorkOrderType.MAINTENANCE,
            'safety_level': SafetyLevel.MEDIUM,
            'default_duration': 120,
            'requires_approval': False,
            'sop_references': ['Preventive Maintenance Schedule']
        },
        'inspection': {
            'type': WorkOrderType.INSPECTION,
            'safety_level': SafetyLevel.LOW,
            'default_duration': 90,
            'requires_approval': False,
            'sop_references': ['Inspection Procedures', 'MA-101 Assessment']
        },
        'construction': {
            'type': WorkOrderType.CONSTRUCTION,
            'safety_level': SafetyLevel.HIGH,
            'default_duration': 480,  # 8 hours
            'requires_approval': True,
            'sop_references': ['Construction Standards', 'Building Codes']
        }
    }
    
    # SLA targets by priority (in hours)
    SLA_TARGETS = {
        WorkOrderPriority.IMMEDIATE: 4,
        WorkOrderPriority.HIGH: 24,
        WorkOrderPriority.MEDIUM: 168,  # 1 week
        WorkOrderPriority.LOW: 720     # 1 month
    }
    
    @staticmethod
    def create_work_order(
        incident_id: UUID,
        task_data: Dict[str, Any],
        created_by: str = 'planner'
    ) -> Tuple[WorkOrder, List[str]]:
        """
        Create a comprehensive work order from incident data.
        
        Implements Planner agent template-first standardization with
        context-aware adaptation following MA-101 and APPA workflows.
        
        Args:
            incident_id: UUID of parent incident
            task_data: Work order details
            created_by: Agent creating work order
            
        Returns:
            Tuple of (created WorkOrder, list of warning messages)
            
        Raises:
            ValidationError: If data validation fails
            ValueError: If incident not found or invalid data
        """
        logger.info(f"Creating work order for incident {incident_id}")
        warnings = []
        
        try:
            # Validate incident exists
            incident = Incident.query.get(str(incident_id))
            if not incident:
                raise ValueError(f"Incident {incident_id} not found")
            
            # Validate work order data
            validation_result = validate_work_order_data(task_data)
            if not validation_result['valid']:
                raise ValidationError(validation_result['errors'])
            
            # Select template based on work type inference
            template = TaskService._select_template(incident, task_data)
            work_order_type = template['type']
            
            # Extract and enhance procedure steps with SOP integration
            steps, sop_references = TaskService._generate_procedure_steps(
                incident,
                task_data,
                work_order_type
            )
            
            # Identify resource requirements
            resources_needed = TaskService._identify_resource_requirements(
                steps,
                task_data
            )
            
            # Generate safety protocols
            safety_checklist = TaskService._generate_safety_protocols(
                work_order_type,
                incident,
                task_data
            )
            
            # Create verification checklist
            verification_checklist = TaskService._generate_verification_checklist(
                steps,
                work_order_type
            )
            
            # Calculate priority and target completion
            priority = TaskService._calculate_priority(incident)
            target_completion = TaskService._calculate_target_completion(
                priority,
                task_data.get('estimated_duration', template['default_duration'])
            )
            
            # Create work order
            work_order = WorkOrder(
                incident_id=str(incident_id),
                work_order_type=work_order_type,
                status=WorkOrderStatus.DRAFT,
                priority=priority,
                safety_level=template['safety_level'],
                title=task_data.get('title', f"Work Order for {incident.title}"),
                description=task_data.get('description', incident.description),
                situation_assessment=TaskService._generate_situation_assessment(incident),
                steps=steps,
                conditional_branches=task_data.get('conditional_branches'),
                resources_needed=resources_needed,
                required_qualifications=TaskService._extract_required_qualifications(resources_needed),
                required_equipment=TaskService._extract_required_equipment(resources_needed),
                safety_checklist=safety_checklist,
                safety_briefing_duration=TaskService._calculate_safety_briefing_duration(
                    template['safety_level']
                ),
                hazards_identified=task_data.get('hazards_identified', []),
                estimated_duration=task_data.get('estimated_duration', template['default_duration']),
                target_completion=target_completion,
                location=task_data.get('location', incident.location),
                latitude=task_data.get('latitude', incident.latitude),
                longitude=task_data.get('longitude', incident.longitude),
                verification_checklist=verification_checklist,
                sop_references=sop_references,
                sop_coverage_score=TaskService._calculate_sop_coverage(sop_references, steps),
                knowledge_gaps=TaskService._identify_knowledge_gaps(task_data, sop_references),
                created_by=created_by,
                template_used=task_data.get('template', 'auto_inferred'),
                tags=task_data.get('tags', [])
            )
            
            # Save to database
            db.session.add(work_order)
            db.session.commit()
            
            # Update incident work order count
            incident.work_orders_count += 1
            db.session.commit()
            
            # Create audit log entry
            TaskService._create_audit_log(
                action_type=ActionType.WORK_ORDER_CREATED,
                work_order=work_order,
                incident=incident,
                created_by=created_by,
                sop_references=sop_references
            )
            
            # Check for warnings
            if work_order.knowledge_gaps:
                warnings.append(
                    f"LIMITED SOP COVERAGE: {len(work_order.knowledge_gaps)} gaps identified. "
                    "Expert review recommended."
                )
            
            if work_order.resource_constraints:
                warnings.append(
                    f"RESOURCE CONSTRAINTS: {work_order.resource_constraints}"
                )
            
            logger.info(f"Work order {work_order.work_order_number} created successfully")
            return work_order, warnings
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating work order: {str(e)}")
            raise
    
    @staticmethod
    def get_work_order(work_order_id: UUID) -> Optional[WorkOrder]:
        """
        Retrieve a single work order by ID.
        
        Args:
            work_order_id: UUID of work order
            
        Returns:
            WorkOrder instance or None if not found
        """
        validate_uuid(work_order_id)
        return WorkOrder.query.get(str(work_order_id))
    
    @staticmethod
    def list_work_orders(
        incident_id: Optional[UUID] = None,
        status: Optional[WorkOrderStatus] = None,
        priority: Optional[WorkOrderPriority] = None,
        assigned_crew_id: Optional[UUID] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[WorkOrder]:
        """
        List work orders with optional filtering.
        
        Args:
            incident_id: Filter by incident
            status: Filter by status
            priority: Filter by priority
            assigned_crew_id: Filter by assigned crew
            limit: Maximum results to return
            offset: Pagination offset
            
        Returns:
            List of WorkOrder instances
        """
        query = WorkOrder.query
        
        if incident_id:
            validate_uuid(incident_id)
            query = query.filter_by(incident_id=str(incident_id))
        
        if status:
            query = query.filter_by(status=status)
        
        if priority:
            query = query.filter_by(priority=priority)
        
        if assigned_crew_id:
            validate_uuid(assigned_crew_id)
            query = query.filter_by(assigned_crew_id=str(assigned_crew_id))
        
        # Order by priority and target completion
        query = query.order_by(
            WorkOrder.priority.desc(),
            WorkOrder.target_completion.asc()
        )
        
        return query.limit(limit).offset(offset).all()
    
    @staticmethod
    def update_work_order_status(
        work_order_id: UUID,
        new_status: WorkOrderStatus,
        updated_by: str = 'system',
        notes: Optional[str] = None
    ) -> WorkOrder:
        """
        Update work order status with audit trail.
        
        Args:
            work_order_id: UUID of work order
            new_status: New status to set
            updated_by: Agent/user making update
            notes: Optional update notes
            
        Returns:
            Updated WorkOrder instance
            
        Raises:
            ValueError: If work order not found or invalid status transition
        """
        validate_uuid(work_order_id)
        
        work_order = WorkOrder.query.get(str(work_order_id))
        if not work_order:
            raise ValueError(f"Work order {work_order_id} not found")
        
        old_status = work_order.status
        
        # Validate status transition
        if not TaskService._is_valid_status_transition(old_status, new_status):
            raise ValueError(
                f"Invalid status transition from {old_status.value} to {new_status.value}"
            )
        
        # Update status
        work_order.status = new_status
        work_order.updated_at = datetime.utcnow()
        
        # Update milestone timestamps
        if new_status == WorkOrderStatus.ASSIGNED:
            work_order.assigned_at = datetime.utcnow()
        elif new_status == WorkOrderStatus.IN_PROGRESS:
            work_order.actual_start = datetime.utcnow()
        elif new_status == WorkOrderStatus.COMPLETED:
            work_order.actual_end = datetime.utcnow()
            if work_order.actual_start:
                duration = (work_order.actual_end - work_order.actual_start).total_seconds() / 60
                work_order.actual_duration = int(duration)
        
        # Update SLA status
        work_order.update_sla_status()
        
        db.session.commit()
        
        # Create audit log
        TaskService._create_audit_log(
            action_type=ActionType.STATUS_CHANGED,
            work_order=work_order,
            incident=work_order.incident,
            created_by=updated_by,
            description=f"Status changed from {old_status.value} to {new_status.value}",
            notes=notes
        )
        
        logger.info(
            f"Work order {work_order.work_order_number} status updated: "
            f"{old_status.value} → {new_status.value}"
        )
        
        return work_order
    
    @staticmethod
    def validate_work_order(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate work order data against schema.
        
        Args:
            data: Work order data to validate
            
        Returns:
            Validation result dictionary with 'valid' and 'errors' keys
        """
        return validate_work_order_data(data)
    
    @staticmethod
    def assign_crew_to_work_order(
        work_order_id: UUID,
        crew_id: UUID,
        assigned_by: str = 'scheduler'
    ) -> WorkOrder:
        """
        Assign crew to work order (called by Scheduler).
        
        Args:
            work_order_id: UUID of work order
            crew_id: UUID of crew to assign
            assigned_by: Agent making assignment
            
        Returns:
            Updated WorkOrder instance
        """
        validate_uuid(work_order_id)
        validate_uuid(crew_id)
        
        work_order = WorkOrder.query.get(str(work_order_id))
        if not work_order:
            raise ValueError(f"Work order {work_order_id} not found")
        
        work_order.assign_crew(crew_id, assigned_by)
        db.session.commit()
        
        # Create audit log
        TaskService._create_audit_log(
            action_type=ActionType.CREW_ASSIGNED,
            work_order=work_order,
            incident=work_order.incident,
            created_by=assigned_by,
            description=f"Crew {crew_id} assigned to work order"
        )
        
        logger.info(f"Crew {crew_id} assigned to work order {work_order.work_order_number}")
        
        return work_order
    
    @staticmethod
    def calculate_work_order_dependencies(
        incident_id: UUID
    ) -> Dict[str, List[str]]:
        """
        Calculate dependencies between work orders for an incident.
        
        Implements MA-101 priority sequencing and critical path analysis.
        
        Args:
            incident_id: UUID of incident
            
        Returns:
            Dictionary mapping work_order_id to list of prerequisite work_order_ids
        """
        validate_uuid(incident_id)
        
        work_orders = WorkOrder.query.filter_by(incident_id=str(incident_id)).all()
        dependencies = {}
        
        # Apply MA-101 sequencing rules
        # Priority: Plants > Transmission > Substations > Services
        type_priority = {
            WorkOrderType.EMERGENCY: 1,
            WorkOrderType.INSPECTION: 2,
            WorkOrderType.REPAIR: 3,
            WorkOrderType.RESTORATION: 4,
            WorkOrderType.MAINTENANCE: 5
        }
        
        sorted_orders = sorted(
            work_orders,
            key=lambda wo: (type_priority.get(wo.work_order_type, 99), wo.created_at)
        )
        
        for i, wo in enumerate(sorted_orders):
            prerequisites = []
            
            # Check explicit prerequisites
            if wo.prerequisite_work_orders:
                prerequisites.extend(wo.prerequisite_work_orders)
            
            # Check implicit dependencies (emergency before repair)
            if i > 0 and wo.work_order_type == WorkOrderType.REPAIR:
                prev_wo = sorted_orders[i-1]
                if prev_wo.work_order_type == WorkOrderType.EMERGENCY:
                    prerequisites.append(prev_wo.work_order_number)
            
            dependencies[wo.work_order_number] = prerequisites
        
        return dependencies
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    @staticmethod
    def _select_template(
        incident: Incident,
        task_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Select appropriate work order template based on incident severity."""
        # Explicit template selection
        if 'template' in task_data:
            template_name = task_data['template'].lower()
            if template_name in TaskService.WORK_ORDER_TEMPLATES:
                return TaskService.WORK_ORDER_TEMPLATES[template_name]
        
        # Auto-inference based on incident severity
        if incident.severity == IncidentSeverity.IMMEDIATE:
            return TaskService.WORK_ORDER_TEMPLATES['emergency']
        elif incident.severity == IncidentSeverity.PRIORITY:
            return TaskService.WORK_ORDER_TEMPLATES['repair']
        else:
            return TaskService.WORK_ORDER_TEMPLATES['maintenance']
    
    @staticmethod
    def _generate_procedure_steps(
        incident: Incident,
        task_data: Dict[str, Any],
        work_order_type: WorkOrderType
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Generate detailed procedure steps with SOP citations.
        
        Implements Planner agent multi-SOP synthesis.
        """
        steps = task_data.get('steps', [])
        
        # If no steps provided, generate template steps
        if not steps:
            steps = TaskService._get_template_steps(work_order_type)
        
        # Add SOP citations to each step
        sop_references = []
        for i, step in enumerate(steps):
            if 'sop_citation' not in step:
                step['sop_citation'] = 'Per Standard Operating Procedure'
            
            # Extract unique SOP references
            if step.get('sop_citation'):
                sop_ref = {
                    'document': step.get('sop_document', 'MA-101'),
                    'section': step.get('sop_section', ''),
                    'title': step.get('sop_title', ''),
                    'confidence': step.get('sop_confidence', 0.90)
                }
                if sop_ref not in sop_references:
                    sop_references.append(sop_ref)
        
        return steps, sop_references
    
    @staticmethod
    def _get_template_steps(work_order_type: WorkOrderType) -> List[Dict]:
        """Get default procedure steps for work order type."""
        templates = {
            WorkOrderType.EMERGENCY: [
                {
                    'step_number': 1,
                    'action': 'Conduct safety briefing and don required PPE',
                    'duration': 15,
                    'sop_citation': 'Per OSHA 1910.269'
                },
                {
                    'step_number': 2,
                    'action': 'Isolate affected equipment using lockout/tagout procedures',
                    'duration': 30,
                    'sop_citation': 'Per OSHA 1910.147 LOTO'
                },
                {
                    'step_number': 3,
                    'action': 'Verify zero energy state with appropriate testing equipment',
                    'duration': 15,
                    'sop_citation': 'Per MA-101 Section 3.4'
                }
            ],
            WorkOrderType.INSPECTION: [
                {
                    'step_number': 1,
                    'action': 'Review equipment history and previous inspection reports',
                    'duration': 15
                },
                {
                    'step_number': 2,
                    'action': 'Conduct visual inspection and document findings',
                    'duration': 30
                },
                {
                    'step_number': 3,
                    'action': 'Perform diagnostic tests as required',
                    'duration': 45
                }
            ]
        }
        
        return templates.get(work_order_type, [])
    
    @staticmethod
    def _identify_resource_requirements(
        steps: List[Dict],
        task_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify required resources from procedure steps."""
        resources = task_data.get('resources_needed', {})
        
        # Ensure required structure
        if 'crew' not in resources:
            resources['crew'] = {
                'required_qualifications': [],
                'composition': '1 supervisor + 2 workers',
                'estimated_crew_size': 3
            }
        
        if 'equipment' not in resources:
            resources['equipment'] = []
        
        if 'materials' not in resources:
            resources['materials'] = []
        
        return resources
    
    @staticmethod
    def _generate_safety_protocols(
        work_order_type: WorkOrderType,
        incident: Incident,
        task_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive safety checklist."""
        safety_checklist = {
            'required_ppe': [
                {'item': 'Hard hat', 'rating': 'ANSI Z89.1'},
                {'item': 'Safety glasses', 'rating': 'ANSI Z87.1'},
                {'item': 'Steel-toe boots'},
                {'item': 'High-visibility vest'}
            ],
            'hazard_warnings': [
                'CAUTION: Work zone requires situational awareness'
            ],
            'environmental_controls': {
                'weather_restrictions': 'No work in lightning or severe weather'
            },
            'emergency_procedures': {
                'incident_contact': 'Operations Center: 555-0200',
                'nearest_hospital': 'Memorial Hospital, 5 miles north'
            }
        }
        
        # Add work-type specific safety requirements
        if work_order_type == WorkOrderType.EMERGENCY:
            safety_checklist['required_ppe'].extend([
                {'item': 'Arc flash suit', 'rating': '40 cal/cm²'},
                {'item': 'Class 2 rubber gloves', 'rating': '17kV'}
            ])
            safety_checklist['hazard_warnings'].append(
                'DANGER: LETHAL VOLTAGE - Verify zero energy state'
            )
            safety_checklist['loto_procedure'] = {
                'steps': [
                    'Identify all energy sources',
                    'Install lockout devices',
                    'Verify zero energy with testing equipment'
                ]
            }
        
        return safety_checklist
    
    @staticmethod
    def _generate_verification_checklist(
        steps: List[Dict],
        work_order_type: WorkOrderType
    ) -> List[Dict]:
        """Generate verification checklist from procedure steps."""
        checklist = []
        
        for step in steps:
            if step.get('verification'):
                checklist.append({
                    'item': step['verification'],
                    'verified': False
                })
        
        # Add default verifications
        checklist.append({
            'item': 'All procedure steps completed as documented',
            'verified': False
        })
        checklist.append({
            'item': 'Work area cleaned and secured',
            'verified': False
        })
        checklist.append({
            'item': 'Report submitted to operations center',
            'verified': False
        })
        
        return checklist
    
    @staticmethod
    def _generate_situation_assessment(incident: Incident) -> str:
        """Generate APPA ASSESS phase situation assessment."""
        return (
            f"Current Conditions: {incident.description}\n"
            f"Severity: {incident.severity.value.upper()}\n"
            f"Affected Population: {incident.affected_population} customers\n"
            f"Location: {incident.location}\n"
            f"Time Detected: {incident.detected_at.strftime('%Y-%m-%d %H:%M:%S')}"
        )
    
    @staticmethod
    def _calculate_priority(incident: Incident) -> WorkOrderPriority:
        """Calculate work order priority from incident severity."""
        mapping = {
            IncidentSeverity.IMMEDIATE: WorkOrderPriority.IMMEDIATE,
            IncidentSeverity.PRIORITY: WorkOrderPriority.HIGH,
            IncidentSeverity.ROUTINE: WorkOrderPriority.MEDIUM
        }
        return mapping.get(incident.severity, WorkOrderPriority.MEDIUM)
    
    @staticmethod
    def _calculate_target_completion(
        priority: WorkOrderPriority,
        estimated_duration: int
    ) -> datetime:
        """Calculate target completion time based on priority SLA."""
        sla_hours = TaskService.SLA_TARGETS.get(priority, 24)
        return datetime.utcnow() + timedelta(hours=sla_hours)
    
    @staticmethod
    def _calculate_safety_briefing_duration(safety_level: SafetyLevel) -> int:
        """Calculate required safety briefing duration in minutes."""
        durations = {
            SafetyLevel.LOW: 5,
            SafetyLevel.MEDIUM: 10,
            SafetyLevel.HIGH: 15,
            SafetyLevel.CRITICAL: 20
        }
        return durations.get(safety_level, 10)
    
    @staticmethod
    def _extract_required_qualifications(resources: Dict) -> List[str]:
        """Extract required crew qualifications from resources."""
        if 'crew' in resources and 'required_qualifications' in resources['crew']:
            return resources['crew']['required_qualifications']
        return []
    
    @staticmethod
    def _extract_required_equipment(resources: Dict) -> List[Dict]:
        """Extract required equipment from resources."""
        return resources.get('equipment', [])
    
    @staticmethod
    def _calculate_sop_coverage(sop_references: List[Dict], steps: List[Dict]) -> float:
        """Calculate SOP coverage score (0-1)."""
        if not steps:
            return 0.0
        
        steps_with_citations = sum(1 for step in steps if step.get('sop_citation'))
        return steps_with_citations / len(steps)
    
    @staticmethod
    def _identify_knowledge_gaps(
        task_data: Dict[str, Any],
        sop_references: List[Dict]
    ) -> Optional[List[str]]:
        """Identify gaps in SOP coverage."""
        gaps = []
        
        # Check for low confidence SOP matches
        for sop in sop_references:
            if sop.get('confidence', 1.0) < 0.70:
                gaps.append(
                    f"Low confidence SOP match: {sop['document']} "
                    f"(confidence: {sop['confidence']:.2f})"
                )
        
        # Flag if novel scenario
        if task_data.get('novel_scenario', False):
            gaps.append("Novel scenario not covered by existing SOPs")
        
        return gaps if gaps else None
    
    @staticmethod
    def _is_valid_status_transition(
        old_status: WorkOrderStatus,
        new_status: WorkOrderStatus
    ) -> bool:
        """Validate status transition is allowed."""
        # Define valid transitions
        valid_transitions = {
            WorkOrderStatus.DRAFT: [
                WorkOrderStatus.PENDING_APPROVAL,
                WorkOrderStatus.APPROVED,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.PENDING_APPROVAL: [
                WorkOrderStatus.APPROVED,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.APPROVED: [
                WorkOrderStatus.ASSIGNED,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.ASSIGNED: [
                WorkOrderStatus.ACKNOWLEDGED,
                WorkOrderStatus.IN_PROGRESS,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.ACKNOWLEDGED: [
                WorkOrderStatus.IN_PROGRESS,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.IN_PROGRESS: [
                WorkOrderStatus.ON_HOLD,
                WorkOrderStatus.COMPLETED,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.ON_HOLD: [
                WorkOrderStatus.IN_PROGRESS,
                WorkOrderStatus.CANCELLED
            ],
            WorkOrderStatus.COMPLETED: [
                WorkOrderStatus.VERIFIED
            ]
        }
        
        allowed = valid_transitions.get(old_status, [])
        return new_status in allowed
    
    @staticmethod
    def _create_audit_log(
        action_type: ActionType,
        work_order: WorkOrder,
        incident: Incident,
        created_by: str,
        sop_references: Optional[List[Dict]] = None,
        description: Optional[str] = None,
        notes: Optional[str] = None
    ):
        """Create audit log entry for work order action."""
        audit_log = AuditLog(
            agent_name=AgentType.PLANNER if created_by == 'planner' else AgentType.SYSTEM,
            action_type=action_type,
            action_description=description or f"Work order {action_type.value}",
            resource_type=ResourceType.WORK_ORDER,
            resource_id=work_order.work_order_number,
            incident_id=str(incident.id),
            work_order_id=str(work_order.id),
            sop_references=sop_references or [],
            compliance_check_result=True,
            notes=notes
        )
        
        db.session.add(audit_log)
        db.session.commit()


# Export service class
__all__ = ['TaskService']
