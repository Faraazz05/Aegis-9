# services/sop_service.py
"""
AEGIS-9 SOP (Standard Operating Procedure) Service

Knowledge base search and retrieval for all 7 agents. Provides access to
emergency management SOPs (FEMA, WHO, NDMA, NIMS, MA-101, APPA, EPA, OSHA)
with agent-specific filtering and relevance scoring.

Implements watsonx Orchestrate Tool 2: SOP Knowledge Search

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
import re
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class SOPService:
    """
    Business logic service for SOP search and retrieval.
    
    Integrates with watsonx Orchestrate Knowledge layer for document search.
    In production, this would connect to a vector database or document store.
    For prototype, implements mock SOP catalog with semantic search simulation.
    
    Reference: Knowledge Base Allocation (33 SOPs across 7 agents)
    """
    
    # Mock SOP catalog based on uploaded knowledge base
    # In production, this would query watsonx Orchestrate Knowledge API
    SOP_CATALOG = {
        # FEMA & Emergency Management
        'FEMA-SLG-101': {
            'id': 'FEMA-SLG-101',
            'title': 'FEMA SLG 101 - All-Hazard Emergency Operations Planning',
            'organization': 'FEMA',
            'category': 'emergency_planning',
            'primary_agents': ['orchestrator', 'sentinel', 'planner'],
            'keywords': [
                'emergency operations plan', 'EOP', 'all-hazard', 'planning',
                'coordination structure', 'role definitions', 'response integration'
            ],
            'sections': {
                '1.0': 'Planning Fundamentals',
                '2.0': 'Team Formation and Organization',
                '3.0': 'Plan Structure and Components',
                '3.2': 'Critical Infrastructure Restoration Priorities',
                '4.0': 'Response and Recovery Integration'
            },
            'applicable_incidents': [
                'power_outage', 'flood', 'hurricane', 'earthquake',
                'infrastructure_failure'
            ],
            'format': 'pdf',
            'url': '/knowledge/FEMA-SLG-101.pdf',
            'confidence_weight': 0.95
        },
        
        'NIMS-ICS': {
            'id': 'NIMS-ICS',
            'title': 'NIMS ICS Volume 3 - Incident Command System Forms',
            'organization': 'DHS/FEMA',
            'category': 'incident_command',
            'primary_agents': ['orchestrator', 'auditor'],
            'keywords': [
                'ICS', 'incident command', 'standardized forms', 'ICS-200',
                'ICS-201', 'ICS-202', 'organization charts', 'communications plan',
                'command structure', 'resource management'
            ],
            'sections': {
                'ICS-200': 'Incident Briefing Form',
                'ICS-201': 'Incident Action Plan Safety Analysis',
                'ICS-202': 'Incident Objectives',
                'ICS-203': 'Organization Assignment List',
                'ICS-204': 'Assignment List',
                'ICS-205': 'Communications Plan'
            },
            'applicable_incidents': ['all'],
            'format': 'pdf',
            'url': '/knowledge/NIMS-ICS-Vol3.pdf',
            'confidence_weight': 1.0
        },
        
        'MA-101': {
            'id': 'MA-101',
            'title': 'EEI MA-101 - Electric Power Industry Storm Restoration Process',
            'organization': 'Edison Electric Institute',
            'category': 'infrastructure_restoration',
            'primary_agents': ['planner', 'scheduler'],
            'keywords': [
                'power restoration', 'storm response', 'restoration priority',
                'power plants', 'transmission', 'substations', 'emergency services',
                'sequential workflow', 'prioritization framework'
            ],
            'sections': {
                '1.0': 'Introduction and Restoration Philosophy',
                '2.0': 'Six-Step Restoration Priority Framework',
                '2.1': 'Step 1: Power Generation Facilities',
                '2.2': 'Step 2: Transmission System',
                '2.3': 'Step 3: Distribution Substations',
                '2.4': 'Step 4: Critical Public Services',
                '2.5': 'Step 5: Large Service Areas',
                '2.6': 'Step 6: Individual Service Restoration',
                '3.0': 'Resource Deployment Strategy',
                '3.4': 'Transformer Isolation and Assessment Procedures',
                '4.0': 'Communications and Coordination'
            },
            'applicable_incidents': [
                'power_outage', 'transformer_failure', 'substation_failure',
                'severe_storm', 'hurricane'
            ],
            'format': 'pdf',
            'url': '/knowledge/MA-101.pdf',
            'confidence_weight': 0.98
        },
        
        'WHO-ERF': {
            'id': 'WHO-ERF',
            'title': 'WHO Emergency Response Framework (ERF) 2.1',
            'organization': 'World Health Organization',
            'category': 'risk_assessment',
            'primary_agents': ['sentinel'],
            'keywords': [
                'risk assessment', 'event grading', '3-level severity',
                'incident management system', 'response coordination',
                'triage methodology', 'WHO grading'
            ],
            'sections': {
                '3.1': 'Multi-Criteria Risk Assessment',
                '3.2': 'Three-Level Severity Grading (Routine/Priority/Immediate)',
                '4.0': 'Incident Management System Structure',
                '5.0': 'Response Coordination Protocols'
            },
            'applicable_incidents': ['all'],
            'format': 'pdf',
            'url': '/knowledge/WHO-ERF-2.1.pdf',
            'confidence_weight': 0.92
        },
        
        'APPA-BEST-PRACTICES': {
            'id': 'APPA-BEST-PRACTICES',
            'title': 'APPA Restoration Best Practices Guidebook',
            'organization': 'American Public Power Association',
            'category': 'field_operations',
            'primary_agents': ['planner', 'scheduler', 'orchestrator'],
            'keywords': [
                'command cycle', 'assess assign execute review', 'AAER',
                'span of control', 'crew delegation', 'mutual aid',
                'incident commander', 'restoration workflow'
            ],
            'sections': {
                '2.0': 'Command Structure and Roles',
                '3.0': 'APPA Command Cycle (Assess-Assign-Execute-Review)',
                '3.4': 'Span of Control Principles (5-7 crews max)',
                '4.0': 'Crew Delegation and Assignment',
                '4.2': 'Work Order Sequencing and Timing',
                '5.0': 'Mutual Aid Coordination',
                '5.1': 'Rest Period Requirements (8-hour minimum)'
            },
            'applicable_incidents': [
                'power_outage', 'infrastructure_failure', 'disaster_response'
            ],
            'format': 'pdf',
            'url': '/knowledge/APPA-Best-Practices.pdf',
            'confidence_weight': 0.95
        },
        
        'NDMA-SOP': {
            'id': 'NDMA-SOP',
            'title': 'NDMA Standard Operating Procedures for Disaster Management',
            'organization': 'National Disaster Management Authority (India)',
            'category': 'disaster_response',
            'primary_agents': ['sentinel', 'orchestrator'],
            'keywords': [
                'disaster response', 'activation protocols', 'NDRF deployment',
                'relief operations', 'control room setup', 'stakeholder coordination',
                'first response', 'horizontal coordination'
            ],
            'sections': {
                '2.0': 'Past Zero Hour - Immediate Response',
                '3.0': 'Response Activation Triggers',
                '4.0': 'NDRF Deployment Checklists',
                '5.0': 'Relief Kit Specifications',
                '6.0': 'Control Room Operations'
            },
            'applicable_incidents': [
                'flood', 'earthquake', 'cyclone', 'fire', 'disaster_response'
            ],
            'format': 'pdf',
            'url': '/knowledge/NDMA-SOP.pdf',
            'confidence_weight': 0.88
        },
        
        'OSHA-1910': {
            'id': 'OSHA-1910',
            'title': 'OSHA 1910 - Occupational Safety Standards',
            'organization': 'OSHA',
            'category': 'safety_compliance',
            'primary_agents': ['planner', 'governor'],
            'keywords': [
                'safety standards', 'lockout tagout', 'LOTO', 'electrical safety',
                'PPE requirements', 'confined space', 'fall protection',
                'hazardous energy', 'work permit'
            ],
            'sections': {
                '1910.147': 'Lockout/Tagout Procedures',
                '1910.269': 'Working on Energized Equipment',
                '1910.132': 'Personal Protective Equipment',
                '1910.146': 'Confined Space Entry'
            },
            'applicable_incidents': ['all'],
            'format': 'pdf',
            'url': '/knowledge/OSHA-1910.pdf',
            'confidence_weight': 1.0
        },
        
        'EPA-POWER-RESILIENCE': {
            'id': 'EPA-POWER-RESILIENCE',
            'title': 'EPA Power Resilience Guide for Water/Wastewater Utilities',
            'organization': 'EPA',
            'category': 'critical_infrastructure',
            'primary_agents': ['planner', 'sentinel'],
            'keywords': [
                'water systems', 'wastewater', 'critical customer',
                'emergency contacts', 'utility coordination', 'power restoration',
                'infrastructure assessment'
            ],
            'sections': {
                '2.0': 'Critical Infrastructure Prioritization Lists',
                '3.0': '24/7 Emergency Contact Protocols',
                '4.0': 'Power Assessment Checklists',
                '5.0': 'Utility Coordination Templates'
            },
            'applicable_incidents': [
                'power_outage', 'water_main_break', 'infrastructure_failure'
            ],
            'format': 'pdf',
            'url': '/knowledge/EPA-Power-Resilience.pdf',
            'confidence_weight': 0.90
        },
        
        'ISO-22301': {
            'id': 'ISO-22301',
            'title': 'ISO 22301 - Business Continuity Management System',
            'organization': 'ISO',
            'category': 'business_continuity',
            'primary_agents': ['governor', 'auditor'],
            'keywords': [
                'business continuity', 'BCP structure', 'plan activation',
                'recovery strategy', 'roles responsibilities', 'compliance',
                'incident response', 'communications procedures'
            ],
            'sections': {
                '4.0': 'Context of the Organization',
                '6.0': 'Planning',
                '7.0': 'Support',
                '8.0': 'Operation',
                '9.0': 'Performance Evaluation',
                '10.0': 'Improvement'
            },
            'applicable_incidents': ['all'],
            'format': 'pdf',
            'url': '/knowledge/ISO-22301.pdf',
            'confidence_weight': 0.93
        },
        
        'NFPA-1600': {
            'id': 'NFPA-1600',
            'title': 'NFPA 1600 - Emergency Preparedness Checklist',
            'organization': 'NFPA',
            'category': 'emergency_preparedness',
            'primary_agents': ['sentinel', 'auditor'],
            'keywords': [
                'preparedness checklist', 'program management', 'risk assessment',
                'emergency response', 'resource management', 'coverage badges',
                'readiness verification'
            ],
            'sections': {
                '1.0': 'Program Management',
                '2.0': 'Planning and Risk Assessment',
                '3.0': 'Emergency Response',
                '4.0': 'Resource Management'
            },
            'applicable_incidents': ['all'],
            'format': 'pdf',
            'url': '/knowledge/NFPA-1600.pdf',
            'confidence_weight': 0.85
        }
    }
    
    # Agent-specific SOP priorities
    AGENT_SOP_MAPPING = {
        'orchestrator': ['NIMS-ICS', 'FEMA-SLG-101', 'APPA-BEST-PRACTICES', 'NDMA-SOP'],
        'sentinel': ['WHO-ERF', 'NDMA-SOP', 'NFPA-1600', 'FEMA-SLG-101', 'EPA-POWER-RESILIENCE'],
        'governor': ['ISO-22301', 'NIMS-ICS', 'OSHA-1910'],
        'planner': ['MA-101', 'APPA-BEST-PRACTICES', 'OSHA-1910', 'EPA-POWER-RESILIENCE'],
        'scheduler': ['APPA-BEST-PRACTICES', 'MA-101'],
        'supply': ['APPA-BEST-PRACTICES'],  # Mutual aid sections
        'auditor': ['NIMS-ICS', 'ISO-22301', 'NFPA-1600']
    }
    
    @staticmethod
    def search_sops(
        query: str,
        agent_name: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Full-text search for SOPs with agent-specific filtering.
        
        Implements Tool 2: SOP Knowledge Search
        
        Args:
            query: Search query (keywords, section numbers, topics)
            agent_name: Optional agent filter (orchestrator, sentinel, etc.)
            limit: Maximum results to return
            
        Returns:
            List of matching SOP sections with relevance scores
        """
        logger.info(f"Searching SOPs: query='{query}', agent={agent_name}")
        
        query_lower = query.lower()
        results = []
        
        # Filter SOPs by agent if specified
        sop_ids_to_search = (
            SOPService.AGENT_SOP_MAPPING.get(agent_name, []) 
            if agent_name 
            else list(SOPService.SOP_CATALOG.keys())
        )
        
        # If agent filter didn't yield specific SOPs, search all
        if not sop_ids_to_search:
            sop_ids_to_search = list(SOPService.SOP_CATALOG.keys())
        
        # Search each SOP
        for sop_id in sop_ids_to_search:
            sop = SOPService.SOP_CATALOG.get(sop_id)
            if not sop:
                continue
            
            # Calculate relevance score
            relevance_score = SOPService._calculate_relevance(
                query_lower,
                sop,
                agent_name
            )
            
            if relevance_score > 0:
                # Find matching sections
                matching_sections = SOPService._find_matching_sections(
                    query_lower,
                    sop
                )
                
                results.append({
                    'sop_id': sop['id'],
                    'title': sop['title'],
                    'organization': sop['organization'],
                    'category': sop['category'],
                    'relevance_score': round(relevance_score, 3),
                    'confidence': sop['confidence_weight'],
                    'matching_sections': matching_sections,
                    'applicable_agents': sop['primary_agents'],
                    'format': sop['format'],
                    'url': sop['url']
                })
        
        # Sort by relevance score
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        logger.info(f"Found {len(results)} matching SOPs")
        return results[:limit]
    
    @staticmethod
    def get_relevant_sops(
        incident_type: str,
        agent_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get SOPs relevant to specific incident type.
        
        Args:
            incident_type: Incident type (power_outage, flood, etc.)
            agent_name: Optional agent filter
            
        Returns:
            List of relevant SOPs sorted by priority
        """
        logger.info(
            f"Getting relevant SOPs: incident_type={incident_type}, "
            f"agent={agent_name}"
        )
        
        results = []
        
        # Filter by agent if specified
        sop_ids_to_check = (
            SOPService.AGENT_SOP_MAPPING.get(agent_name, [])
            if agent_name
            else list(SOPService.SOP_CATALOG.keys())
        )
        
        if not sop_ids_to_check:
            sop_ids_to_check = list(SOPService.SOP_CATALOG.keys())
        
        for sop_id in sop_ids_to_check:
            sop = SOPService.SOP_CATALOG.get(sop_id)
            if not sop:
                continue
            
            # Check if SOP applies to this incident type
            if (incident_type in sop['applicable_incidents'] or 
                'all' in sop['applicable_incidents']):
                
                # Calculate priority based on primary agent match
                priority = 1.0
                if agent_name and agent_name in sop['primary_agents']:
                    priority = 1.5  # Boost for primary agent match
                
                results.append({
                    'sop_id': sop['id'],
                    'title': sop['title'],
                    'organization': sop['organization'],
                    'category': sop['category'],
                    'priority': priority,
                    'confidence': sop['confidence_weight'],
                    'sections': sop['sections'],
                    'primary_agents': sop['primary_agents'],
                    'format': sop['format'],
                    'url': sop['url'],
                    'keywords': sop['keywords']
                })
        
        # Sort by priority
        results.sort(key=lambda x: x['priority'], reverse=True)
        
        logger.info(f"Found {len(results)} relevant SOPs for {incident_type}")
        return results
    
    @staticmethod
    def get_sop_content(
        sop_id: str,
        section: Optional[str] = None,
        format: str = 'json'
    ) -> Dict[str, Any]:
        """
        Retrieve full SOP content or specific section.
        
        Args:
            sop_id: SOP identifier
            section: Optional section number (e.g., '3.4')
            format: Return format ('json', 'markdown', 'pdf_url')
            
        Returns:
            SOP content in requested format
        """
        logger.info(f"Retrieving SOP: {sop_id}, section={section}, format={format}")
        
        sop = SOPService.SOP_CATALOG.get(sop_id)
        if not sop:
            raise ValueError(f"SOP {sop_id} not found")
        
        # For PDF format, return URL
        if format == 'pdf_url':
            return {
                'sop_id': sop_id,
                'title': sop['title'],
                'format': 'pdf',
                'url': sop['url']
            }
        
        # For specific section
        if section:
            section_title = sop['sections'].get(section)
            if not section_title:
                raise ValueError(f"Section {section} not found in {sop_id}")
            
            content = {
                'sop_id': sop_id,
                'title': sop['title'],
                'section_number': section,
                'section_title': section_title,
                'organization': sop['organization'],
                'confidence': sop['confidence_weight']
            }
        else:
            # Return full SOP metadata
            content = {
                'sop_id': sop_id,
                'title': sop['title'],
                'organization': sop['organization'],
                'category': sop['category'],
                'sections': sop['sections'],
                'applicable_incidents': sop['applicable_incidents'],
                'primary_agents': sop['primary_agents'],
                'confidence': sop['confidence_weight'],
                'format': sop['format'],
                'url': sop['url']
            }
        
        # Format as markdown if requested
        if format == 'markdown':
            return {
                'content': SOPService._format_as_markdown(content),
                'metadata': content
            }
        
        return content
    
    @staticmethod
    def get_sop_citation(
        sop_id: str,
        section: Optional[str] = None
    ) -> str:
        """
        Generate properly formatted SOP citation.
        
        Args:
            sop_id: SOP identifier
            section: Optional section number
            
        Returns:
            Citation string (e.g., "Per MA-101 Section 3.4, ...")
        """
        sop = SOPService.SOP_CATALOG.get(sop_id)
        if not sop:
            return f"Per {sop_id}"
        
        title_short = sop['id']
        
        if section:
            section_title = sop['sections'].get(section, '')
            if section_title:
                return f"Per {title_short} Section {section} ({section_title})"
            else:
                return f"Per {title_short} Section {section}"
        else:
            return f"Per {title_short}"
    
    @staticmethod
    def build_search_index() -> Dict[str, Any]:
        """
        Build search index for faster lookups.
        
        In production, this would create vector embeddings and index in
        watsonx Discovery or Elasticsearch. For prototype, returns metadata.
        
        Returns:
            Index statistics
        """
        logger.info("Building SOP search index")
        
        total_sops = len(SOPService.SOP_CATALOG)
        total_sections = sum(
            len(sop['sections']) 
            for sop in SOPService.SOP_CATALOG.values()
        )
        
        categories = set(
            sop['category'] 
            for sop in SOPService.SOP_CATALOG.values()
        )
        
        organizations = set(
            sop['organization']
            for sop in SOPService.SOP_CATALOG.values()
        )
        
        index_stats = {
            'total_sops': total_sops,
            'total_sections': total_sections,
            'categories': list(categories),
            'organizations': list(organizations),
            'indexed_at': datetime.utcnow().isoformat(),
            'status': 'ready'
        }
        
        logger.info(f"Index built: {total_sops} SOPs, {total_sections} sections")
        return index_stats
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    @staticmethod
    def _calculate_relevance(
        query: str,
        sop: Dict[str, Any],
        agent_name: Optional[str]
    ) -> float:
        """Calculate relevance score for SOP based on query."""
        score = 0.0
        
        # Check title match
        if any(word in sop['title'].lower() for word in query.split()):
            score += 0.3
        
        # Check keyword matches
        keyword_matches = sum(
            1 for keyword in sop['keywords']
            if keyword in query
        )
        if keyword_matches > 0:
            score += min(keyword_matches * 0.15, 0.45)
        
        # Check section title matches
        section_matches = sum(
            1 for section_title in sop['sections'].values()
            if any(word in section_title.lower() for word in query.split())
        )
        if section_matches > 0:
            score += min(section_matches * 0.1, 0.25)
        
        # Boost for primary agent match
        if agent_name and agent_name in sop['primary_agents']:
            score *= 1.3
        
        # Apply confidence weight
        score *= sop['confidence_weight']
        
        return score
    
    @staticmethod
    def _find_matching_sections(
        query: str,
        sop: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """Find sections within SOP that match query."""
        matches = []
        
        for section_num, section_title in sop['sections'].items():
            # Check if query matches section
            if any(word in section_title.lower() for word in query.split()):
                matches.append({
                    'section': section_num,
                    'title': section_title
                })
        
        return matches
    
    @staticmethod
    def _format_as_markdown(content: Dict) -> str:
        """Format SOP content as markdown."""
        md = f"# {content['title']}\n\n"
        md += f"**Organization:** {content['organization']}\n\n"
        
        if 'section_number' in content:
            md += f"## Section {content['section_number']}: {content['section_title']}\n\n"
        elif 'sections' in content:
            md += "## Sections\n\n"
            for sec_num, sec_title in content['sections'].items():
                md += f"- **{sec_num}:** {sec_title}\n"
        
        return md


# Export service class
__all__ = ['SOPService']
