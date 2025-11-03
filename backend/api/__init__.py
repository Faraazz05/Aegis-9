# api/__init__.py
"""
AEGIS-9 API Layer Initialization

Registers all API blueprints for watsonx Orchestrate tool integration.
Provides RESTful endpoints for 7 agents to access backend services.

API Modules:
- tasks: Work order management (Planner)
- calendar: Crew scheduling (Scheduler)
- inventory: Parts and procurement (Supply)
- audit: Compliance logging (Auditor)
- knowledge: SOP search (All agents)
- voice: ElevenLabs TTS integration

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
from flask import Blueprint, jsonify, request
from typing import Dict, Any

logger = logging.getLogger(__name__)


def create_api_blueprint() -> Blueprint:
    """
    Create and configure main API blueprint with all sub-blueprints.
    
    Returns:
        Configured Blueprint with all API routes registered
    """
    # Create main API blueprint
    api = Blueprint('api', __name__, url_prefix='/api/v1')
    
    # Import sub-blueprints (matching actual file structure)
    from .tasks import bp as tasks_bp          # Work orders (Planner)
    from .calendar import bp as calendar_bp    # Crew scheduling (Scheduler)
    from .inventory import bp as inventory_bp  # Parts/procurement (Supply)
    from .audit import bp as audit_bp          # Compliance (Auditor)
    from .knowledge import bp as knowledge_bp  # SOP search (All agents)
    from .voice import bp as voice_bp          # TTS integration
    from .agents import agents_bp          
    from .approval import approvals_bp     

    
    # Register sub-blueprints
    api.register_blueprint(tasks_bp, url_prefix='/tasks')
    api.register_blueprint(calendar_bp, url_prefix='/calendar')
    api.register_blueprint(inventory_bp, url_prefix='/inventory')
    api.register_blueprint(audit_bp, url_prefix='/audit')
    api.register_blueprint(knowledge_bp, url_prefix='/knowledge')
    api.register_blueprint(voice_bp, url_prefix='/voice')
    api.register_blueprint(agents_bp, url_prefix='/agents')
    api.register_blueprint(approvals_bp, url_prefix='/approvals')

    
    # Register error handlers
    register_error_handlers(api)
    
    # Register request/response middleware
    register_middleware(api)
    
    # Add root endpoint
    register_root_endpoint(api)

    # Log successful registration
    
    logger.info("API blueprints registered successfully")
    
    return api


def register_error_handlers(api: Blueprint):
    """
    Register global error handlers for API.
    
    Args:
        api: Blueprint to register handlers on
    """
    
    @api.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request errors."""
        return jsonify({
            'error': 'Bad Request',
            'message': str(error),
            'status': 400
        }), 400
    
    @api.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors."""
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource was not found',
            'status': 404
        }), 404
    
    @api.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error."""
        logger.error(f"Internal error: {str(error)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'status': 500
        }), 500
    
    @api.errorhandler(Exception)
    def handle_exception(error):
        """Handle all uncaught exceptions."""
        logger.error(f"Unhandled exception: {str(error)}", exc_info=True)
        
        # Check if it's a known validation error
        if hasattr(error, 'status_code'):
            return jsonify({
                'error': error.__class__.__name__,
                'message': str(error),
                'status': error.status_code
            }), error.status_code
        
        # Generic error response
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'status': 500
        }), 500


def register_middleware(api: Blueprint):
    """
    Register request/response middleware.
    
    Args:
        api: Blueprint to register middleware on
    """
    
    @api.before_request
    def log_request():
        """Log incoming requests."""
        logger.info(
            f"API Request: {request.method} {request.path} "
            f"from {request.remote_addr}"
        )
    
    @api.after_request
    def add_cors_headers(response):
        """Add CORS headers to all responses."""
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        return response
    
    @api.after_request
    def add_cache_headers(response):
        """Add cache control headers."""
        # Prevent caching of API responses by default
        if 'Cache-Control' not in response.headers:
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
        return response


def register_root_endpoint(api: Blueprint):
    """
    Add API documentation endpoint.
    
    Args:
        api: Blueprint to add endpoint to
    """
    
    @api.route('/', methods=['GET'])
    def api_info():
        """
        Get API information and available endpoints.
        
        Returns:
            JSON with API metadata and endpoint listing
        """
        return jsonify({
            'name': 'AEGIS-9 API',
            'version': '1.0.0',
            'description': 'Multi-Agent Disaster Coordination System API',
            'base_url': '/api/v1',
            'endpoints': {
                'tasks': {
                    'path': '/api/v1/tasks',
                    'description': 'Work order management (Planner agent)',
                    'agent': 'planner'
                },
                'calendar': {
                    'path': '/api/v1/calendar',
                    'description': 'Crew scheduling and availability (Scheduler agent)',
                    'agent': 'scheduler'
                },
                'inventory': {
                    'path': '/api/v1/inventory',
                    'description': 'Parts catalog and procurement (Supply agent)',
                    'agent': 'supply'
                },
                'audit': {
                    'path': '/api/v1/audit',
                    'description': 'Compliance logging and reporting (Auditor agent)',
                    'agent': 'auditor'
                },
                'knowledge': {
                    'path': '/api/v1/knowledge',
                    'description': 'SOP search and retrieval (All agents)',
                    'agent': 'all'
                },
                'voice': {
                    'path': '/api/v1/voice',
                    'description': 'Text-to-speech integration (ElevenLabs)',
                    'agent': 'system'
                }
            },
            'tools_implemented': {
                'Tool 2': 'SOP Knowledge Search (knowledge/search)',
                'Tool 27': 'Crew Availability Checker (calendar/crews/available)',
                'Tool 28': 'Skill Matcher (calendar/crews/skilled)',
                'Tool 31': 'Travel Time Calculator (calendar/travel-time)',
                'Tool 32': 'Parts Search (inventory/search)',
                'Tool 33': 'Stock Availability (inventory/stock)',
                'Tool 34': 'Parts Reservation (inventory/reserve)',
                'Tool 35': 'Vendor Lookup (inventory/vendors)',
                'Tool 36': 'Procurement Cost (inventory/cost-estimate)',
                'Tool 39': 'Compliance Report (audit/compliance-report)',
                'Tool 43': 'Cache Manager (integrated in services)'
            },
            'authentication': 'API Key (X-API-Key header)',
            'rate_limiting': '100 requests/minute',
            'documentation': '/api/v1/docs'
        })
    
    @api.route('/tools', methods=['GET'])
    def list_tools():
        """
        List all watsonx Orchestrate tools implemented.
        
        Returns:
            JSON with complete tool catalog
        """
        return jsonify({
            'total_tools': 11,
            'tools': [
                {
                    'id': 'tool_2',
                    'name': 'SOP Knowledge Search',
                    'endpoint': '/api/v1/knowledge/search',
                    'method': 'POST',
                    'agents': ['all'],
                    'description': 'Search Standard Operating Procedures'
                },
                {
                    'id': 'tool_27',
                    'name': 'Crew Availability Checker',
                    'endpoint': '/api/v1/calendar/crews/available',
                    'method': 'POST',
                    'agents': ['scheduler'],
                    'description': 'Find available crews in time window'
                },
                {
                    'id': 'tool_28',
                    'name': 'Skill Matcher',
                    'endpoint': '/api/v1/calendar/crews/skilled',
                    'method': 'POST',
                    'agents': ['scheduler'],
                    'description': 'Find crews with required skills'
                },
                {
                    'id': 'tool_31',
                    'name': 'Travel Time Calculator',
                    'endpoint': '/api/v1/calendar/travel-time',
                    'method': 'POST',
                    'agents': ['scheduler'],
                    'description': 'Calculate travel time between locations'
                },
                {
                    'id': 'tool_32',
                    'name': 'Parts Search',
                    'endpoint': '/api/v1/inventory/search',
                    'method': 'POST',
                    'agents': ['supply'],
                    'description': 'Search parts catalog'
                },
                {
                    'id': 'tool_33',
                    'name': 'Stock Availability Checker',
                    'endpoint': '/api/v1/inventory/stock',
                    'method': 'POST',
                    'agents': ['supply'],
                    'description': 'Check stock availability'
                },
                {
                    'id': 'tool_34',
                    'name': 'Parts Reservation',
                    'endpoint': '/api/v1/inventory/reserve',
                    'method': 'POST',
                    'agents': ['supply'],
                    'description': 'Reserve parts for work order'
                },
                {
                    'id': 'tool_35',
                    'name': 'Vendor Lookup',
                    'endpoint': '/api/v1/inventory/vendors',
                    'method': 'POST',
                    'agents': ['supply'],
                    'description': 'Lookup emergency vendors'
                },
                {
                    'id': 'tool_36',
                    'name': 'Procurement Cost Calculator',
                    'endpoint': '/api/v1/inventory/cost-estimate',
                    'method': 'POST',
                    'agents': ['supply'],
                    'description': 'Calculate procurement costs'
                },
                {
                    'id': 'tool_39',
                    'name': 'Compliance Report Generator',
                    'endpoint': '/api/v1/audit/compliance-report',
                    'method': 'POST',
                    'agents': ['auditor'],
                    'description': 'Generate compliance reports'
                },
                {
                    'id': 'tool_43',
                    'name': 'Cache Manager',
                    'endpoint': 'Integrated in services layer',
                    'method': 'N/A',
                    'agents': ['system'],
                    'description': 'Performance optimization caching'
                }
            ]
        })


# Export blueprint creation function
__all__ = ['create_api_blueprint']
