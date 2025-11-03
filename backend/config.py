"""
AEGIS-9 Backend Configuration Module

Centralized configuration management for Flask application.
Handles environment variables, database connections, logging, security,
and service integrations for the AEGIS-9 multi-agent disaster
coordination system.

Features:
  - Environment-specific configs (dev/test/prod)
  - Complete watsonx Agent integration (7 agents)
  - WebSocket/Socket.IO CORS configuration
  - Feature flags for optional functionality
  - Comprehensive validation and logging
  - Security hardening for production
  - Frontend-exportable constants

Author: AEGIS-9 Development Team
Version: 2.0.0 (watsonx Agent Integration Ready)
Python: 3.10+
"""

import os
import logging
import sys
from datetime import timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv


# ============================================================================
# SETUP: Load environment variables
# ============================================================================

basedir = Path(__file__).parent.absolute()
load_dotenv(basedir / '.env')


# ============================================================================
# HELPER: Environment Variable Validators
# ============================================================================

def get_env_str(key: str, default: str = '', required: bool = False) -> str:
    """Safely get string from environment with validation."""
    value = os.getenv(key, default).strip()
    if required and not value:
        raise ValueError(f'❌ Required environment variable missing: {key}')
    return value


def get_env_bool(key: str, default: bool = False) -> bool:
    """Safely get boolean from environment."""
    return os.getenv(key, str(default)).lower() in ('true', '1', 'yes')


def get_env_int(key: str, default: int = 0) -> int:
    """Safely get integer from environment."""
    try:
        return int(os.getenv(key, default))
    except ValueError:
        return default


def get_env_list(key: str, default: str = '', separator: str = ',') -> List[str]:
    """Safely get comma-separated list from environment."""
    value = os.getenv(key, default).strip()
    if not value:
        return []
    return [item.strip() for item in value.split(separator) if item.strip()]


# ============================================================================
# BASE CONFIGURATION CLASS
# ============================================================================

class Config:
    """
    Base configuration class with shared settings.
    All config subclasses inherit from this.
    """

    # ==================== CORE APPLICATION ====================
    APP_NAME = 'AEGIS-9'
    VERSION = '2.0.0'
    DEBUG = False
    TESTING = False
    PROPAGATE_EXCEPTIONS = True
    
    SECRET_KEY = get_env_str('SECRET_KEY', required=True)
    
    # ==================== FLASK CORE ====================
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    JSON_AS_ASCII = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    TRAP_BAD_REQUEST_ERRORS = True
    
    # ==================== SQLALCHEMY / DATABASE ====================
    SQLALCHEMY_DATABASE_URI = get_env_str(
        'DATABASE_URL',
        f'sqlite:///{basedir}/aegis9.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_RECORD_QUERIES = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'max_overflow': 20,
        'echo_pool': False,
    }
    
    # Database paths
    DATABASE_SCHEMA_PATH = basedir / 'database' / 'schema.sql'
    DATABASE_SEED_PATH = basedir / 'database' / 'seed_data.sql'
    
    # ==================== LOGGING ====================
    LOG_LEVEL = get_env_str('LOG_LEVEL', 'INFO')
    LOG_FORMAT = (
        '%(asctime)s - %(name)s - %(levelname)s - '
        '[%(filename)s:%(lineno)d] - %(message)s'
    )
    LOG_FILE_PATH = basedir / 'logs' / 'aegis9.log'
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT = 5
    
    # ==================== CACHING ====================
    REDIS_URL = get_env_str('REDIS_URL', 'redis://localhost:6379/0')
    CACHE_TYPE = get_env_str('CACHE_TYPE', 'simple')  # simple | redis | filesystem
    CACHE_DEFAULT_TIMEOUT = 300
    CACHE_KEY_PREFIX = 'aegis9_'
    ENABLE_RESPONSE_CACHE = get_env_bool('ENABLE_RESPONSE_CACHE', True)
    RESPONSE_CACHE_TTL = 300
    
    # ==================== REST API CORS ====================
    CORS_ORIGINS = get_env_list(
        'CORS_ORIGINS',
        'http://127.0.0.1:3000,http://localhost:3000'
    )
    CORS_METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']
    CORS_ALLOW_HEADERS = [
        'Content-Type',
        'Authorization',
        'X-Request-ID',
        'X-API-Key'
    ]
    CORS_EXPOSE_HEADERS = ['X-Request-ID', 'X-Response-Time', 'X-Total-Count']
    CORS_MAX_AGE = 3600
    CORS_SUPPORTS_CREDENTIALS = True
    
    # ==================== WEBSOCKET / SOCKET.IO ====================
    # Feature flag for real-time updates
    FEATURE_REAL_TIME_UPDATES = get_env_bool('FEATURE_REAL_TIME_UPDATES', True)
    
    # Explicit UI origins (separate from REST CORS)
    UI_ORIGINS = get_env_list(
        'UI_ORIGINS',
        'http://127.0.0.1:3000,http://localhost:3000'
    )
    
    # Socket.IO specific settings
    SOCKETIO_CORS_ORIGINS = get_env_list(
        'SOCKETIO_CORS_ORIGINS',
        get_env_str('UI_ORIGINS', 'http://127.0.0.1:3000,http://localhost:3000')
    )
    SOCKETIO_CORS_CREDENTIALS = get_env_bool('SOCKETIO_CORS_CREDENTIALS', True)
    SOCKETIO_PATH = get_env_str('SOCKETIO_PATH', '/socket.io')
    
    # Socket.IO performance tuning (milliseconds in env, seconds for SocketIO)
    SOCKETIO_PING_INTERVAL = get_env_int('SOCKETIO_PING_INTERVAL_MS', 25000) / 1000.0
    SOCKETIO_PING_TIMEOUT = get_env_int('SOCKETIO_PING_TIMEOUT_MS', 60000) / 1000.0
    SOCKETIO_ASYNC_MODE = get_env_str('SOCKETIO_ASYNC_MODE', 'threading')
    SOCKETIO_TRANSPORTS = ['websocket', 'polling']
    
    # ==================== SECURITY ====================
    # JWT
    JWT_SECRET_KEY = get_env_str('JWT_SECRET_KEY', required=True)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = 'HS256'
    
    # Rate limiting
    RATELIMIT_ENABLED = get_env_bool('RATELIMIT_ENABLED', True)
    RATELIMIT_DEFAULT = get_env_str('RATELIMIT_DEFAULT', '100 per hour')
    RATELIMIT_STORAGE_URL = REDIS_URL
    
    # ==================== IBM CLOUD SERVICES ====================
    
    # IBM Cloud API Key
    IBM_CLOUD_API_KEY = get_env_str('IBM_CLOUD_API_KEY', required=True)
    IBM_CLOUD_Resource_Group= get_env_str('IBM_CLOUD_Resource_Group', required=True)

    
    # watsonx Orchestrate - Main Configuration
    WATSONX_ORCHESTRATE_URL = get_env_str('WATSONX_ORCHESTRATE_URL', required=True)

    WATSONX_ORCHESTRATE_INSTANCE_ID = get_env_str('WATSONX_ORCHESTRATE_INSTANCE_ID',required=True)
    
    # watsonx API Configuration
    WATSONX_API_KEY = IBM_CLOUD_API_KEY  # Use same as IBM Cloud API Key
    
# ==================== 7 AGENT IDS FROM .ENV ====================
# Each agent gets a unique ID from environment variables
# These are mapped from your watsonx Agent Builder console

    WATSONX_AGENT_IDS = {
    'orchestrator': {
        'agent_id': get_env_str('WATSONX_Agent_Orchestrate_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Orchestrate_ENV_ID', required=True),
    },
    'sentinel': {
        'agent_id': get_env_str('WATSONX_Agent_Sentinel_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Sentinel_ENV_ID', required=True),
    },
    'governor': {
        'agent_id': get_env_str('WATSONX_Agent_Governor_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Governor_ENV_ID', required=True),
    },
    'planner': {
        'agent_id': get_env_str('WATSONX_Agent_Planner_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Planner_ENV_ID', required=True),
    },
    'scheduler': {
        'agent_id': get_env_str('WATSONX_Agent_Scheduler_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Scheduler_ENV_ID', required=True),
    },
    'supply': {
        'agent_id': get_env_str('WATSONX_Agent_Supply_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Supply_ENV_ID', required=True),
    },
    'auditor': {
        'agent_id': get_env_str('WATSONX_Agent_Auditor_ID', required=True),
        'environment_id': get_env_str('WATSONX_Agent_Auditor_ENV_ID', required=True),
    },
}

# ==================== EXTERNAL SERVICES ====================

# ElevenLabs Text-to-Speech
    VOICE_ENABLED = get_env_bool('VOICE_ENABLED', True)
    ELEVENLABS_API_KEY = get_env_str('ELEVENLABS_API_KEY', required=True)
    ELEVENLABS_VOICE_ID = get_env_str('ELEVENLABS_VOICE_ID', '21m00Tcm4TlvDq8ikWAM')
    ELEVENLABS_MODEL_ID = get_env_str(
        'ELEVENLABS_MODEL_ID',
        'eleven_monolingual_v1'
    )
    
    # Email (SMTP)
    MAIL_SERVER = get_env_str('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = get_env_int('MAIL_PORT', 587)
    MAIL_USE_TLS = get_env_bool('MAIL_USE_TLS', True)
    MAIL_USERNAME = get_env_str('MAIL_USERNAME', '')
    MAIL_PASSWORD = get_env_str('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = get_env_str(
        'MAIL_DEFAULT_SENDER',
        'noreply@aegis9.org'
    )
    
    # SMS (Twilio)
    TWILIO_ACCOUNT_SID = get_env_str('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = get_env_str('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = get_env_str('TWILIO_PHONE_NUMBER', '')
    
    # ==================== VOICE / TTS ====================
    VOICE_SAMPLE_RATE = 44100
    VOICE_OUTPUT_FORMAT = 'mp3'
    VOICE_CACHE_ENABLED = True
    VOICE_CACHE_PATH = basedir / 'cache' / 'voice'
    
    # ==================== API DOCUMENTATION ====================
    SWAGGER_ENABLED = get_env_bool('SWAGGER_ENABLED', True)
    SWAGGER_URL = '/api/docs'
    SWAGGER_TITLE = 'AEGIS-9 API Documentation'
    SWAGGER_VERSION = VERSION
    SWAGGER_DESCRIPTION = 'Multi-Agent Disaster Coordination System'
    
    # ==================== MONITORING & METRICS ====================
    ENABLE_METRICS = get_env_bool('ENABLE_METRICS', True)
    METRICS_PORT = get_env_int('METRICS_PORT', 9090)
    REQUEST_TIMEOUT = 30
    
    # ==================== DEPLOYMENT ====================
    HOST = get_env_str('HOST', '0.0.0.0')
    PORT = get_env_int('PORT', 5000)
    WORKERS = get_env_int('WORKERS', 4)
    CODE_ENGINE_ENABLED = get_env_bool('CODE_ENGINE_ENABLED', False)
    
# ==================== AGENT METADATA CONFIGURATION ====================
    AGENTS = {
    'orchestrator': {
        'id': WATSONX_AGENT_IDS['orchestrator']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['orchestrator']['environment_id'],
        'name': 'Orchestrator',
        'role': 'Central Coordinator',
        'priority': 1,
        'color': '#0f62fe',
        'description': 'Central coordination and decision-making agent',
        'enabled': True,
    },
    'sentinel': {
        'id': WATSONX_AGENT_IDS['sentinel']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['sentinel']['environment_id'],
        'name': 'Sentinel',
        'role': 'Incident Triage & Risk Assessment',
        'priority': 2,
        'color': '#da1e28',
        'description': 'Real-time incident monitoring and risk evaluation',
        'enabled': True,
    },
    'governor': {
        'id': WATSONX_AGENT_IDS['governor']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['governor']['environment_id'],
        'name': 'Governor',
        'role': 'XAI & Governance Gate',
        'priority': 3,
        'color': '#24a148',
        'description': 'Explainable AI oversight and compliance governance',
        'enabled': True,
    },
    'planner': {
        'id': WATSONX_AGENT_IDS['planner']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['planner']['environment_id'],
        'name': 'Planner',
        'role': 'Work Order Generation',
        'priority': 4,
        'color': '#8a3ffc',
        'description': 'Strategic work order planning and sequencing',
        'enabled': True,
    },
    'scheduler': {
        'id': WATSONX_AGENT_IDS['scheduler']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['scheduler']['environment_id'],
        'name': 'Scheduler',
        'role': 'Resource Allocation',
        'priority': 5,
        'color': '#ff832b',
        'description': 'Crew and resource scheduling optimization',
        'enabled': True,
    },
    'supply': {
        'id': WATSONX_AGENT_IDS['supply']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['supply']['environment_id'],
        'name': 'Supply',
        'role': 'Inventory Management',
        'priority': 6,
        'color': '#198038',
        'description': 'Parts inventory and procurement management',
        'enabled': True,
    },
    'auditor': {
        'id': WATSONX_AGENT_IDS['auditor']['agent_id'],
        'environment_id': WATSONX_AGENT_IDS['auditor']['environment_id'],
        'name': 'Auditor',
        'role': 'Compliance & Audit Trail',
        'priority': 7,
        'color': '#002d9c',
        'description': 'FEMA compliance and audit logging',
        'enabled': True,
        }
    }

    # ==================== TASK MANAGEMENT ====================
    TASK_STATUSES = [
        'pending', 'approved', 'in_progress', 'completed', 'failed', 'cancelled'
    ]
    TASK_PRIORITIES = ['low', 'medium', 'high', 'critical']
    TASK_TYPES = [
        'inspection', 'repair', 'maintenance', 'emergency', 'audit'
    ]
    
    # SLA thresholds (hours)
    SLA_CRITICAL = 2
    SLA_HIGH = 8
    SLA_MEDIUM = 24
    SLA_LOW = 72
    
    # ==================== CREW MANAGEMENT ====================
    CREW_SKILLS = [
        'electrical', 'mechanical', 'civil', 'hvac',
        'plumbing', 'safety', 'inspection', 'emergency_response'
    ]
    
    CREW_CERTIFICATIONS = [
        'electrical_license', 'safety_certification', 'hazmat',
        'confined_space', 'high_voltage', 'first_aid'
    ]
    
    # ==================== INVENTORY ====================
    INVENTORY_CATEGORIES = [
        'electrical', 'mechanical', 'tools',
        'safety_equipment', 'consumables', 'vehicles'
    ]
    
    RESERVATION_STATUSES = [
        'pending', 'confirmed', 'allocated', 'returned', 'cancelled'
    ]
    
    LOW_STOCK_THRESHOLD = 10
    
    # ==================== AUDIT & COMPLIANCE ====================
    AUDIT_EVENT_TYPES = [
        'incident_created', 'incident_updated', 'work_order_created',
        'work_order_assigned', 'approval_requested', 'approval_granted',
        'approval_denied', 'resource_reserved', 'task_completed',
        'audit_exported'
    ]
    
    COMPLIANCE_STANDARDS = [
        'NERC', 'OSHA', 'EPA', 'FEMA',
        'ISO_9001', 'ISO_22301', 'ISO_45001', 'ISO_14001', 'NIMS'
    ]
    
    AUDIT_RETENTION_DAYS = 2555  # 7 years for FEMA compliance
    
    # ==================== SOP & KNOWLEDGE BASE ====================
    KNOWLEDGE_BASE_PATH = basedir.parent / 'knowledge' / 'sops'
    SOP_CATEGORIES = [
        'power_restoration', 'disaster_management', 'incident_command',
        'infrastructure', 'safety', 'compliance'
    ]
    
    SEARCH_MAX_RESULTS = 10
    SEARCH_RELEVANCE_THRESHOLD = 0.7
    
    # ==================== NOTIFICATIONS ====================
    NOTIFICATION_CHANNELS = ['email', 'sms', 'webhook', 'in_app']
    
    # ==================== FEATURE FLAGS ====================
    FEATURE_FLAGS = {
        'real_time_updates': FEATURE_REAL_TIME_UPDATES,
        'voice_synthesis': VOICE_ENABLED,
        'rate_limiting': RATELIMIT_ENABLED,
        'response_cache': ENABLE_RESPONSE_CACHE,
        'metrics': ENABLE_METRICS,
        'swagger_docs': SWAGGER_ENABLED,
    }

    # ============================================================================
    # INITIALIZATION & VALIDATION
    # ============================================================================

    @staticmethod
    def init_app(app):
        """Initialize app with environment-specific configuration."""
        # Create required directories
        Config.LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        Config.VOICE_CACHE_PATH.mkdir(parents=True, exist_ok=True)
        
        # SQLite directory if needed
        if 'sqlite' in Config.SQLALCHEMY_DATABASE_URI:
            db_path = Path(
                Config.SQLALCHEMY_DATABASE_URI.replace('sqlite:///', '')
            )
            db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logging
        Config._setup_logging()
        
        # Validate configuration
        Config._validate_config(app)
    
    @staticmethod
    def _setup_logging():
        """Configure logging with console and file handlers."""
        from logging.handlers import RotatingFileHandler
        
        Config.LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger()
        logger.setLevel(getattr(logging, Config.LOG_LEVEL))
        logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, Config.LOG_LEVEL))
        console_fmt = logging.Formatter(Config.LOG_FORMAT)
        console_handler.setFormatter(console_fmt)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            Config.LOG_FILE_PATH,
            maxBytes=Config.LOG_MAX_BYTES,
            backupCount=Config.LOG_BACKUP_COUNT
        )
        file_handler.setLevel(getattr(logging, Config.LOG_LEVEL))
        file_fmt = logging.Formatter(Config.LOG_FORMAT)
        file_handler.setFormatter(file_fmt)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        return logger
    
    @staticmethod
    def _validate_config(app):
        """Validate critical configuration settings."""
        logger = logging.getLogger(__name__)
        
        # ==================== watsonx Agent Validation ====================
        logger.info('=' * 70)
        logger.info('🔍 VALIDATING WATSONX AGENT CONFIGURATION')
        logger.info('=' * 70)
        
        all_agents_valid = True
        for agent_name, agent_data in Config.WATSONX_AGENT_IDS.items():
            agent_id = agent_data['agent_id']
            env_id = agent_data['environment_id']

            if agent_id and agent_id != '':
                logger.info(f'✅ {agent_name.upper():12} | Agent: {agent_id} | Env: {env_id}')
            else:
                logger.error(f'❌ {agent_name.upper():12} | MISSING ')
                all_agents_valid = False
        
        if not all_agents_valid:
            raise ValueError(
                '❌ One or more watsonx agent IDs are missing from .env. '
                'Please set all WATSONX_AGENT_*_ID variables.'
            )
        
        # ==================== watsonx Orchestrate Validation ====================
        logger.info('=' * 70)
        logger.info('🔍 VALIDATING WATSONX ORCHESTRATE CONFIGURATION')
        logger.info('=' * 70)
        
        if not Config.WATSONX_ORCHESTRATE_URL:
            raise ValueError('❌ WATSONX_ORCHESTRATE_URL not set in .env')
        logger.info(f'✅ URL: {Config.WATSONX_ORCHESTRATE_URL}')
        
        if not Config.WATSONX_ORCHESTRATE_INSTANCE_ID:
            raise ValueError('❌ WATSONX_ORCHESTRATE_INSTANCE_ID not set in .env')
        logger.info(f'✅ Instance ID: {Config.WATSONX_ORCHESTRATE_INSTANCE_ID}')
        
        if not Config.WATSONX_ORCHESTRATE_PROJECT_ID:
            raise ValueError('❌ WATSONX_ORCHESTRATE_PROJECT_ID not set in .env')
        logger.info(f'✅ Project ID: {Config.WATSONX_ORCHESTRATE_PROJECT_ID}')
        
        # ==================== Socket.IO CORS Validation ====================
        if Config.FEATURE_REAL_TIME_UPDATES:
            if not Config.SOCKETIO_CORS_ORIGINS or '*' in Config.SOCKETIO_CORS_ORIGINS:
                logger.warning(
                    '⚠️  Socket.IO CORS using wildcard/empty origins. '
                    'Set SOCKETIO_CORS_ORIGINS in .env for production.'
                )
            else:
                logger.info(
                    f'✅ Socket.IO CORS origins: '
                    f'{", ".join(Config.SOCKETIO_CORS_ORIGINS)}'
                )
        
        # ==================== Production Secret Key Validation ====================
        if (not Config.DEBUG and
            'dev-key' in Config.SECRET_KEY.lower()):
            raise ValueError(
                '❌ SECRET_KEY must be changed from default in production!'
            )
        
        logger.info('=' * 70)
        logger.info('✅ ALL CONFIGURATION VALIDATIONS PASSED')
        logger.info('=' * 70)


# ============================================================================
# ENVIRONMENT-SPECIFIC CONFIGURATIONS
# ============================================================================

class DevelopmentConfig(Config):
    """Development environment - permissive, verbose logging."""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = True
    SQLALCHEMY_RECORD_QUERIES = True
    LOG_LEVEL = 'DEBUG'
    CACHE_TYPE = 'simple'
    RATELIMIT_ENABLED = False
    
    # Permissive CORS for dev
    CORS_ORIGINS = [
        'http://127.0.0.1:3000',
        'http://localhost:3000',
        'http://127.0.0.1:5000',
        'http://localhost:5000',
        'http://127.0.0.1:8080',
        'http://localhost:8080'
    ]
    SOCKETIO_CORS_ORIGINS = CORS_ORIGINS
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        logger = logging.getLogger(__name__)
        logger.info('=' * 70)
        logger.info('🚀 AEGIS-9 DEVELOPMENT MODE')
        logger.info(
            f"   Real-time: {'✅ ON' if cls.FEATURE_REAL_TIME_UPDATES else '❌ OFF'}"
        )
        logger.info(f"   Socket.IO path: {cls.SOCKETIO_PATH}")
        logger.info(f"   DB: {cls.SQLALCHEMY_DATABASE_URI}")
        logger.info('=' * 70)


class TestingConfig(Config):
    """Testing environment - in-memory DB, mocked watsonx."""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    CACHE_TYPE = 'simple'
    RATELIMIT_ENABLED = False
    WTF_CSRF_ENABLED = False
    FEATURE_REAL_TIME_UPDATES = False
    
    # Mock watsonx for testing (but still requires .env vars to load)
    WATSONX_API_VERSION = '2023-07-05'
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        logger = logging.getLogger(__name__)
        logger.info('=' * 70)
        logger.info('🧪 AEGIS-9 TESTING MODE')
        logger.info('   DB: sqlite:///:memory:')
        logger.info('   Real-time: ❌ OFF (mocked)')
        logger.info('=' * 70)


class ProductionConfig(Config):
    """Production environment - strict security, external logging."""
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_RECORD_QUERIES = False
    LOG_LEVEL = get_env_str('LOG_LEVEL', 'WARNING')
    
    # Production DB (IBM Db2)
    SQLALCHEMY_DATABASE_URI = get_env_str(
        'DATABASE_URL',
        'db2+ibm_db://user:password@hostname:port/database'
    )
    
    # Strict CORS (no wildcards, explicit origins only)
    CORS_ORIGINS = get_env_list('CORS_ORIGINS', '')
    SOCKETIO_CORS_ORIGINS = get_env_list('SOCKETIO_CORS_ORIGINS', '')
    
    # Validate required production settings
    SECRET_KEY = get_env_str('SECRET_KEY', required=True)
    if not SECRET_KEY or 'dev-key' in (SECRET_KEY or '').lower():
        raise ValueError(
            '❌ SECRET_KEY must be set to secure value in production'
        )
    
    if not CORS_ORIGINS or '' in CORS_ORIGINS:
        raise ValueError(
            '❌ CORS_ORIGINS must be explicitly set in production'
        )
    
    if not SOCKETIO_CORS_ORIGINS or '' in SOCKETIO_CORS_ORIGINS:
        raise ValueError(
            '❌ SOCKETIO_CORS_ORIGINS must be explicitly set in production'
        )
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        
        # Add syslog handler for production
        from logging.handlers import SysLogHandler
        syslog = SysLogHandler()
        syslog.setLevel(logging.WARNING)
        app.logger.addHandler(syslog)
        
        logger = logging.getLogger(__name__)
        logger.info('=' * 70)
        logger.info('🔒 AEGIS-9 PRODUCTION MODE')
        logger.info(f"   Version: {cls.VERSION}")
        logger.info(f"   DB: Db2 (production)")
        logger.info(f"   Socket.IO: {'✅ ON' if cls.FEATURE_REAL_TIME_UPDATES else '❌ OFF'}")
        logger.info(f"   CORS origins: {len(cls.CORS_ORIGINS)} configured")
        logger.info('=' * 70)


# ============================================================================
# CONFIGURATION REGISTRY & LOADER
# ============================================================================

config_dict = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}


def get_config(env: str = None) -> Config:
    """
    Get configuration class for environment.
    
    Args:
        env: 'development', 'testing', 'production', or None
             (defaults to FLASK_ENV env var or 'development')
    
    Returns:
        Configuration class
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    return config_dict.get(env, config_dict['default'])


# ============================================================================
# FRONTEND-EXPORTABLE CONSTANTS
# ============================================================================
# These can be imported by frontend UI to access backend configuration
# Usage: from config import get_frontend_constants
# Returns: Dictionary with agents, API endpoints, and settings

def get_frontend_constants() -> Dict[str, Any]:
    """
    Get backend configuration constants for frontend UI.
    
    This function exports safe, public configuration to the frontend
    (no API keys, secrets, or sensitive data included).
    
    Returns:
        Dictionary with agents, features, and UI configuration
    """
    cfg = Config()
    
    return {
        'app': {
            'name': Config.APP_NAME,
            'version': Config.VERSION,
            'environment': os.getenv('FLASK_ENV', 'development'),
        },
        'agents': {
            agent_name: {
                'id': agent_data['id'],
                'name': agent_data['name'],
                'role': agent_data['role'],
                'color': agent_data['color'],
                'description': agent_data['description'],
                'priority': agent_data['priority'],
                'enabled': agent_data['enabled'],
            }
            for agent_name, agent_data in Config.AGENTS.items()
        },
        'features': Config.FEATURE_FLAGS,
        'api': {
            'base_url': f"http://{Config.HOST}:{Config.PORT}/api/v1",
            'timeout': Config.REQUEST_TIMEOUT,
        },
        'websocket': {
            'enabled': Config.FEATURE_REAL_TIME_UPDATES,
            'path': Config.SOCKETIO_PATH,
            'transports': Config.SOCKETIO_TRANSPORTS,
        },
        'sla': {
            'critical': Config.SLA_CRITICAL,
            'high': Config.SLA_HIGH,
            'medium': Config.SLA_MEDIUM,
            'low': Config.SLA_LOW,
        },
        'statuses': {
            'tasks': Config.TASK_STATUSES,
            'priorities': Config.TASK_PRIORITIES,
            'types': Config.TASK_TYPES,
        }
    }


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'Config',
    'DevelopmentConfig',
    'TestingConfig',
    'ProductionConfig',
    'config_dict',
    'get_config',
    'get_frontend_constants',
    'get_env_str',
    'get_env_bool',
    'get_env_int',
    'get_env_list',
]


print("✅ AEGIS-9 config.py module loaded successfully.")
print(f"   Environment: {os.getenv('FLASK_ENV', 'development')}")
# End of config.py