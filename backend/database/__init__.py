# database/__init__.py
"""
AEGIS-9 Database Initialization Module

Provides SQLAlchemy database setup, initialization, and utility functions
for the AEGIS-9 multi-agent disaster coordination system.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
import os
from pathlib import Path
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from typing import Optional

# Initialize SQLAlchemy extension
db = SQLAlchemy()

# Logger for database operations
logger = logging.getLogger(__name__)


def init_db(app: Flask) -> None:

    """
    Initialize the database extension with Flask application.
    
    This function:
    - Binds SQLAlchemy to the Flask app
    - Creates all tables defined in models
    - Loads schema.sql if tables don't exist
    - Optionally loads seed_data.sql for development
    
    Args:
        app: Flask application instance
        
    Returns:
        None
    """
    
    with app.app_context():
        try:
            # Create all tables from models
            logger.info("Creating database tables...")
            db.create_all()
            
            # Check if database needs initialization
            if _is_database_empty():
                logger.warning("Database is empty. Loading schema...")
                _load_schema(app)
                
                # Load seed data in development mode
                if app.config.get('FLASK_ENV') == 'development':
                    logger.info("Development mode detected. Loading seed data...")
                    _load_seed_data(app)
            
            logger.info("✅ Database initialization completed successfully")
            
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {str(e)}")
            raise


def reset_db(app: Flask) -> None:
    """
    Drop all tables and reinitialize the database.
    
    **WARNING**: This will destroy all data. Use only in development/testing.
    
    Args:
        app: Flask application instance
        
    Returns:
        None
    """
    with app.app_context():
        try:
            logger.warning("⚠️  Dropping all database tables...")
            db.drop_all()
            
            logger.info("Recreating database tables...")
            db.create_all()
            
            logger.info("Loading fresh seed data...")
            _load_seed_data(app)
            
            logger.info("✅ Database reset completed successfully")
            
        except Exception as e:
            logger.error(f"❌ Database reset failed: {str(e)}")
            raise


def _is_database_empty() -> bool:
    """
    Check if the database has any tables.
    
    Returns:
        bool: True if database is empty, False otherwise
    """
    try:
        # Try to query the database metadata
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        return len(tables) == 0
    except Exception as e:
        logger.warning(f"Could not check database state: {str(e)}")
        return True


def _load_schema(app: Flask) -> None:
    """
    Load SQL schema from schema.sql file.
    
    Args:
        app: Flask application instance
        
    Returns:
        None
    """
    schema_path = app.config.get('DATABASE_SCHEMA_PATH')
    
    if not schema_path or not Path(schema_path).exists():
        logger.warning(f"Schema file not found at {schema_path}")
        return
    
    try:
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        # Execute schema SQL statements
        with db.engine.connect() as conn:
            # Split by semicolon and execute each statement
            statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
            for statement in statements:
                if statement:
                    conn.execute(text(statement))
                    conn.commit()
        
        logger.info(f"✅ Schema loaded from {schema_path}")
        
    except Exception as e:
        logger.error(f"Failed to load schema: {str(e)}")
        raise


def _load_seed_data(app: Flask) -> None:
    """
    Load seed data from seed_data.sql file.
    
    Args:
        app: Flask application instance
        
    Returns:
        None
    """
    seed_path = app.config.get('DATABASE_SEED_PATH')
    
    if not seed_path or not Path(seed_path).exists():
        logger.warning(f"Seed data file not found at {seed_path}")
        return
    
    try:
        with open(seed_path, 'r') as f:
            seed_sql = f.read()
        
        # Execute seed data SQL statements
        with db.engine.connect() as conn:
            # Split by semicolon and execute each statement
            statements = [s.strip() for s in seed_sql.split(';') if s.strip()]
            for statement in statements:
                if statement:
                    try:
                        conn.execute(text(statement))
                        conn.commit()
                    except Exception as e:
                        # Continue even if some seed data already exists
                        logger.debug(f"Seed statement skipped (may already exist): {str(e)}")
        
        logger.info(f"✅ Seed data loaded from {seed_path}")
        
    except Exception as e:
        logger.error(f"Failed to load seed data: {str(e)}")
        # Don't raise - seed data is optional


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_conn, connection_record):
    """
    Enable SQLite foreign key constraints.
    
    SQLite doesn't enforce foreign keys by default. This event listener
    enables foreign key constraints for all SQLite connections.
    
    Args:
        dbapi_conn: Database API connection
        connection_record: Connection record
        
    Returns:
        None
    """
    if 'sqlite' in str(dbapi_conn):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def get_or_create(model, **kwargs):
    """
    Get an existing database record or create a new one.
    
    Utility function for idempotent database operations. Useful for
    ensuring reference data exists without duplicates.
    
    Args:
        model: SQLAlchemy model class
        **kwargs: Field values to match/create
        
    Returns:
        tuple: (instance, created) where created is True if new record
        
    Example:
        crew, created = get_or_create(Crew, name="Team Alpha", status="available")
    """
    instance = db.session.query(model).filter_by(**kwargs).first()
    
    if instance:
        return instance, False
    else:
        instance = model(**kwargs)
        db.session.add(instance)
        db.session.commit()
        return instance, True


def bulk_insert(model, records: list) -> int:
    """
    Efficiently insert multiple records at once.
    
    Args:
        model: SQLAlchemy model class
        records: List of dictionaries with field values
        
    Returns:
        int: Number of records inserted
        
    Example:
        count = bulk_insert(AuditLog, [
            {"event_type": "incident_created", "actor": "sentinel"},
            {"event_type": "crew_assigned", "actor": "scheduler"}
        ])
    """
    try:
        db.session.bulk_insert_mappings(model, records)
        db.session.commit()
        return len(records)
    except Exception as e:
        db.session.rollback()
        logger.error(f"Bulk insert failed: {str(e)}")
        raise


def execute_raw_sql(sql: str, params: Optional[dict] = None):
    """
    Execute raw SQL query with optional parameters.
    
    Args:
        sql: SQL query string
        params: Optional dictionary of parameters
        
    Returns:
        Result proxy for SELECT queries, None for others
        
    Example:
        results = execute_raw_sql(
            "SELECT * FROM incidents WHERE priority = :priority",
            {"priority": "critical"}
        )
    """
    try:
        with db.engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            conn.commit()
            
            # Return results for SELECT queries
            if sql.strip().upper().startswith('SELECT'):
                return result.fetchall()
            return None
            
    except Exception as e:
        logger.error(f"Raw SQL execution failed: {str(e)}")
        raise


def backup_database(backup_path: str) -> bool:
    """
    Create a backup of the SQLite database.
    
    Args:
        backup_path: Path where backup file should be saved
        
    Returns:
        bool: True if backup successful, False otherwise
    """
    import shutil
    from datetime import datetime
    
    try:
        # Only works for SQLite databases
        db_url = db.engine.url
        if 'sqlite' not in str(db_url):
            logger.warning("Backup only supported for SQLite databases")
            return False
        
        # Get database file path
        db_path = str(db_url).replace('sqlite:///', '')
        
        if not Path(db_path).exists():
            logger.error(f"Database file not found: {db_path}")
            return False
        
        # Create backup with timestamp
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        backup_file = f"{backup_path}_backup_{timestamp}.db"
        
        shutil.copy2(db_path, backup_file)
        logger.info(f"✅ Database backed up to {backup_file}")
        return True
        
    except Exception as e:
        logger.error(f"Database backup failed: {str(e)}")
        return False


def get_table_count(table_name: str) -> int:
    """
    Get the number of rows in a specific table.
    
    Args:
        table_name: Name of the table
        
    Returns:
        int: Number of rows in the table
    """
    try:
        result = db.session.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
        return result.scalar()
    except Exception as e:
        logger.error(f"Failed to count rows in {table_name}: {str(e)}")
        return 0


def get_database_info() -> dict:
    """
    Get comprehensive database information.
    
    Returns:
        dict: Database statistics and metadata
    """
    inspector = db.inspect(db.engine)
    tables = inspector.get_table_names()
    
    info = {
        'database_url': str(db.engine.url),
        'total_tables': len(tables),
        'tables': {},
    }
    
    for table in tables:
        try:
            count = get_table_count(table)
            columns = [col['name'] for col in inspector.get_columns(table)]
            info['tables'][table] = {
                'row_count': count,
                'column_count': len(columns),
                'columns': columns
            }
        except Exception as e:
            logger.debug(f"Could not get info for table {table}: {str(e)}")
    
    return info


# Export all public functions and the db instance
__all__ = [
    'db',
    'init_db',
    'reset_db',
    'get_or_create',
    'bulk_insert',
    'execute_raw_sql',
    'backup_database',
    'get_table_count',
    'get_database_info'
]
