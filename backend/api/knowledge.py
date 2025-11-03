# api/knowledge.py
"""
AEGIS-9 Knowledge API

REST endpoints for SOP (Standard Operating Procedure) search and retrieval.
Provides access to 33-SOP knowledge base across all 7 agents with semantic
search, agent-specific filtering, and provenance tracking.

Primary Agent: ALL agents use this
Knowledge Base: 33 SOPs (FEMA, WHO, NDMA, NIMS, MA-101, APPA, EPA, OSHA, ISO, NFPA)

Implements watsonx Orchestrate Tool:
- Tool 2: SOP Knowledge Search

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from flask import Blueprint, request, jsonify
from typing import Dict, Any

from services.sop_service import SOPService
from services.cache_service import CacheService

logger = logging.getLogger(__name__)

# Create blueprint
bp = Blueprint('knowledge', __name__)


# ============================================================================
# SOP SEARCH ENDPOINTS (Tool 2)
# ============================================================================

@bp.route('/search', methods=['GET', 'POST'])
def search_sops():
    """
    Search Standard Operating Procedures with keyword matching.
    
    Implements Tool 2: SOP Knowledge Search
    
    GET /api/v1/knowledge/search?query=transformer&agent=planner&limit=10
    
    POST /api/v1/knowledge/search
    {
        "query": "transformer isolation procedures",
        "agent_name": "planner",  # optional: orchestrator|sentinel|governor|planner|scheduler|supply|auditor
        "limit": 10  # optional, default 10
    }
    
    Query Parameters (GET):
    - query: Search keywords (required)
    - agent_name: Filter by agent (optional)
    - limit: Max results (optional, default 10)
    
    Response:
    {
        "success": true,
        "results": [
            {
                "sop_id": "MA-101",
                "title": "EEI MA-101 - Electric Power Industry Storm Restoration Process",
                "organization": "Edison Electric Institute",
                "category": "infrastructure_restoration",
                "relevance_score": 0.92,
                "confidence": 0.98,
                "matching_sections": [
                    {
                        "section": "3.4",
                        "title": "Transformer Isolation and Assessment Procedures"
                    }
                ],
                "applicable_agents": ["planner", "scheduler"],
                "format": "pdf",
                "url": "/knowledge/MA-101.pdf"
            }
        ],
        "total": 3,
        "query": "transformer isolation",
        "agent_filter": "planner"
    }
    """
    try:
        # Handle both GET and POST
        if request.method == 'POST':
            data = request.get_json() or {}
            query = data.get('query')
            agent_name = data.get('agent_name')
            limit = data.get('limit', 10)
        else:
            query = request.args.get('query')
            agent_name = request.args.get('agent_name')
            limit = int(request.args.get('limit', 10))
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'query parameter is required'
            }), 400
        
        # Try to get from cache
        cache_key = f"sop_search:{query}:{agent_name}:{limit}"
        cached_result = CacheService.get_cached_response(
            cache_key, 
            namespace='sop'
        )
        
        if cached_result:
            logger.info(f"SOP search cache hit: {query}")
            return jsonify({
                'success': True,
                'cached': True,
                **cached_result
            }), 200
        
        # Search SOPs
        results = SOPService.search_sops(
            query=query,
            agent_name=agent_name,
            limit=limit
        )
        
        response_data = {
            'results': results,
            'total': len(results),
            'query': query,
            'agent_filter': agent_name
        }
        
        # Cache results (30 minute TTL for SOPs)
        CacheService.set_cache(
            cache_key,
            response_data,
            namespace='sop',
            data_type='sop_search'
        )
        
        logger.info(f"SOP search: '{query}' returned {len(results)} results")
        
        return jsonify({
            'success': True,
            'cached': False,
            **response_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error searching SOPs: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# INCIDENT-SPECIFIC SOP ENDPOINTS
# ============================================================================

@bp.route('/incident/<incident_type>', methods=['GET'])
def get_sops_for_incident_type(incident_type: str):
    """
    Get relevant SOPs for specific incident type.
    
    GET /api/v1/knowledge/incident/{incident_type}
    
    Query Parameters:
    - agent_name: Filter by agent (optional)
    
    Supported Incident Types:
    - power_outage
    - transformer_failure
    - substation_failure
    - water_main_break
    - flood
    - hurricane
    - earthquake
    - fire
    - infrastructure_failure
    - disaster_response
    
    Response:
    {
        "success": true,
        "incident_type": "transformer_failure",
        "sops": [
            {
                "sop_id": "MA-101",
                "title": "EEI MA-101 - Electric Power Industry Storm Restoration Process",
                "organization": "Edison Electric Institute",
                "category": "infrastructure_restoration",
                "priority": 1.5,  # Higher for primary agent match
                "confidence": 0.98,
                "sections": {
                    "3.4": "Transformer Isolation and Assessment Procedures",
                    ...
                },
                "primary_agents": ["planner", "scheduler"],
                "format": "pdf",
                "url": "/knowledge/MA-101.pdf",
                "keywords": ["transformer", "isolation", "assessment", ...]
            }
        ],
        "total": 4,
        "agent_filter": null
    }
    """
    try:
        agent_name = request.args.get('agent_name')
        
        # Try to get from cache
        cache_key = f"incident_sops:{incident_type}:{agent_name}"
        cached_result = CacheService.get_cached_response(
            cache_key,
            namespace='sop'
        )
        
        if cached_result:
            logger.info(f"Incident SOPs cache hit: {incident_type}")
            return jsonify({
                'success': True,
                'cached': True,
                **cached_result
            }), 200
        
        # Get relevant SOPs
        sops = SOPService.get_relevant_sops(
            incident_type=incident_type,
            agent_name=agent_name
        )
        
        response_data = {
            'incident_type': incident_type,
            'sops': sops,
            'total': len(sops),
            'agent_filter': agent_name
        }
        
        # Cache results
        CacheService.set_cache(
            cache_key,
            response_data,
            namespace='sop',
            data_type='sop_search'
        )
        
        logger.info(f"Incident SOPs: {incident_type} returned {len(sops)} SOPs")
        
        return jsonify({
            'success': True,
            'cached': False,
            **response_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting incident SOPs: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# SOP DOCUMENT RETRIEVAL
# ============================================================================

@bp.route('/sop/<sop_id>', methods=['GET'])
def get_sop_document(sop_id: str):
    """
    Fetch specific SOP document or section.
    
    GET /api/v1/knowledge/sop/{sop_id}
    
    Query Parameters:
    - section: Specific section number (optional, e.g., "3.4")
    - format: json|markdown|pdf_url (optional, default json)
    
    Response (full document):
    {
        "success": true,
        "sop": {
            "sop_id": "MA-101",
            "title": "EEI MA-101 - Electric Power Industry Storm Restoration Process",
            "organization": "Edison Electric Institute",
            "category": "infrastructure_restoration",
            "sections": {
                "1.0": "Introduction and Restoration Philosophy",
                "2.0": "Six-Step Restoration Priority Framework",
                "2.1": "Step 1: Power Generation Facilities",
                ...
            },
            "applicable_incidents": ["power_outage", "transformer_failure", ...],
            "primary_agents": ["planner", "scheduler"],
            "confidence": 0.98,
            "format": "pdf",
            "url": "/knowledge/MA-101.pdf"
        }
    }
    
    Response (specific section):
    {
        "success": true,
        "sop": {
            "sop_id": "MA-101",
            "title": "EEI MA-101 - Electric Power Industry Storm Restoration Process",
            "section_number": "3.4",
            "section_title": "Transformer Isolation and Assessment Procedures",
            "organization": "Edison Electric Institute",
            "confidence": 0.98
        }
    }
    """
    try:
        section = request.args.get('section')
        output_format = request.args.get('format', 'json')
        
        # Try to get from cache
        cache_key = f"sop_doc:{sop_id}:{section}:{output_format}"
        cached_result = CacheService.get_cached_response(
            cache_key,
            namespace='sop'
        )
        
        if cached_result:
            logger.info(f"SOP document cache hit: {sop_id}")
            if output_format == 'markdown':
                return jsonify({
                    'success': True,
                    'cached': True,
                    **cached_result
                }), 200
            else:
                return jsonify({
                    'success': True,
                    'cached': True,
                    'sop': cached_result
                }), 200
        
        # Get SOP content
        sop_content = SOPService.get_sop_content(
            sop_id=sop_id,
            section=section,
            format=output_format
        )
        
        # Cache results
        CacheService.set_cache(
            cache_key,
            sop_content,
            namespace='sop',
            data_type='sop_search'
        )
        
        logger.info(f"SOP document retrieved: {sop_id} section={section}")
        
        if output_format == 'markdown':
            return jsonify({
                'success': True,
                'cached': False,
                **sop_content
            }), 200
        else:
            return jsonify({
                'success': True,
                'cached': False,
                'sop': sop_content
            }), 200
        
    except ValueError as e:
        logger.warning(f"SOP not found: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404
        
    except Exception as e:
        logger.error(f"Error retrieving SOP: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/sop/<sop_id>/citation', methods=['GET'])
def get_sop_citation(sop_id: str):
    """
    Generate properly formatted SOP citation.
    
    GET /api/v1/knowledge/sop/{sop_id}/citation?section=3.4
    
    Query Parameters:
    - section: Section number (optional)
    
    Response:
    {
        "success": true,
        "citation": "Per MA-101 Section 3.4 (Transformer Isolation and Assessment Procedures)",
        "sop_id": "MA-101",
        "section": "3.4"
    }
    """
    try:
        section = request.args.get('section')
        
        citation = SOPService.get_sop_citation(
            sop_id=sop_id,
            section=section
        )
        
        return jsonify({
            'success': True,
            'citation': citation,
            'sop_id': sop_id,
            'section': section
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating citation: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# KNOWLEDGE BASE MANAGEMENT
# ============================================================================

@bp.route('/catalog', methods=['GET'])
def get_sop_catalog():
    """
    Get complete SOP catalog.
    
    GET /api/v1/knowledge/catalog
    
    Response:
    {
        "success": true,
        "catalog": {
            "total_sops": 10,
            "categories": ["emergency_planning", "infrastructure_restoration", ...],
            "organizations": ["FEMA", "EEI", "WHO", ...],
            "sops": [
                {
                    "sop_id": "MA-101",
                    "title": "...",
                    "organization": "EEI",
                    "category": "infrastructure_restoration",
                    "primary_agents": ["planner", "scheduler"]
                }
            ]
        }
    }
    """
    try:
        from services.sop_service import SOPService
        
        catalog = {
            'total_sops': len(SOPService.SOP_CATALOG),
            'categories': list(set(
                sop['category'] for sop in SOPService.SOP_CATALOG.values()
            )),
            'organizations': list(set(
                sop['organization'] for sop in SOPService.SOP_CATALOG.values()
            )),
            'sops': [
                {
                    'sop_id': sop_id,
                    'title': sop['title'],
                    'organization': sop['organization'],
                    'category': sop['category'],
                    'primary_agents': sop['primary_agents']
                }
                for sop_id, sop in SOPService.SOP_CATALOG.items()
            ]
        }
        
        return jsonify({
            'success': True,
            'catalog': catalog
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting catalog: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/index', methods=['POST'])
def build_search_index():
    """
    Build/rebuild search index for SOPs.
    
    POST /api/v1/knowledge/index
    
    Response:
    {
        "success": true,
        "index_stats": {
            "total_sops": 10,
            "total_sections": 45,
            "categories": [...],
            "organizations": [...],
            "indexed_at": "2025-10-29T14:30:00Z",
            "status": "ready"
        }
    }
    """
    try:
        index_stats = SOPService.build_search_index()
        
        logger.info("SOP search index built successfully")
        
        return jsonify({
            'success': True,
            'index_stats': index_stats
        }), 200
        
    except Exception as e:
        logger.error(f"Error building index: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/agents', methods=['GET'])
def get_agent_sop_mapping():
    """
    Get SOP assignments by agent.
    
    GET /api/v1/knowledge/agents?agent=planner
    
    Query Parameters:
    - agent: Specific agent to query (optional)
    
    Response:
    {
        "success": true,
        "mapping": {
            "planner": ["MA-101", "APPA-BEST-PRACTICES", "OSHA-1910", "EPA-POWER-RESILIENCE"],
            "scheduler": ["APPA-BEST-PRACTICES", "MA-101"],
            ...
        }
    }
    """
    try:
        agent = request.args.get('agent')
        
        if agent:
            sops = SOPService.AGENT_SOP_MAPPING.get(agent, [])
            return jsonify({
                'success': True,
                'agent': agent,
                'sops': sops,
                'total': len(sops)
            }), 200
        else:
            return jsonify({
                'success': True,
                'mapping': SOPService.AGENT_SOP_MAPPING
            }), 200
        
    except Exception as e:
        logger.error(f"Error getting agent mapping: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# Export blueprint
__all__ = ['bp']
