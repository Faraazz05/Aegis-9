# backend/database/load_json_data.py
"""
AEGIS-9 JSON Data Loader

Loads all JSON sample data files (crews, incidents, inventory, vendors)
into the database. Run this after initializing schema and seed data.

Author: AEGIS-9 Development Team
Version: 1.0.0

Usage:
    python -m database.load_json_data
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import uuid

from flask import current_app
from database import db
from models.incident import Incident, IncidentType, IncidentStatus, IncidentSeverity, IncidentPriority
from models.crew import Crew
# Add other model imports as needed

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_crews_json(data_path: Path) -> int:
    """Load crews from crews.json"""
    logger.info("Loading crews from JSON...")
    
    try:
        with open(data_path / 'crews.json', 'r') as f:
            data = json.load(f)
        
        crews_data = data.get('crews', [])
        count = 0
        
        for crew_json in crews_data:
            try:
                # Check if crew already exists
                existing = Crew.query.filter_by(crew_number=crew_json.get('crew_number')).first()
                if existing:
                    logger.debug(f"Crew {crew_json.get('crew_number')} already exists, skipping")
                    continue
                
                # Create crew record
                crew = Crew(
                    id=crew_json.get('id', str(uuid.uuid4())),
                    crew_number=crew_json.get('crew_number'),
                    name=crew_json.get('name'),
                    crew_chief=crew_json.get('crew_chief'),
                    crew_chief_contact=crew_json.get('crew_chief_contact'),
                    crew_size=crew_json.get('crew_size', 1),
                    status=crew_json.get('status', 'off_duty'),
                    shift_type=crew_json.get('shift_type', 'day'),
                    experience_level=crew_json.get('experience_level', 'journeyman'),
                    years_experience=crew_json.get('years_experience'),
                    skills=crew_json.get('skills', []),
                    certifications=crew_json.get('certifications', {}),
                    home_base=crew_json.get('home_base'),
                    current_location=crew_json.get('current_location'),
                    current_latitude=crew_json.get('current_latitude'),
                    current_longitude=crew_json.get('current_longitude'),
                    primary_contact=crew_json.get('primary_contact'),
                    is_active=crew_json.get('is_active', True)
                )
                
                db.session.add(crew)
                count += 1
                
            except Exception as e:
                logger.error(f"Error loading crew {crew_json.get('name')}: {str(e)}")
                continue
        
        db.session.commit()
        logger.info(f"Loaded {count} crews from JSON")
        return count
        
    except Exception as e:
        logger.error(f"Failed to load crews: {str(e)}")
        db.session.rollback()
        return 0


def load_incidents_json(data_path: Path) -> int:
    """Load incidents from incidents_sample.json"""
    logger.info("Loading incidents from JSON...")
    
    try:
        with open(data_path / 'incidents_sample.json', 'r') as f:
            data = json.load(f)
        
        incidents_data = data.get('incidents', [])
        count = 0
        
        for inc_json in incidents_data:
            try:
                # Check if incident already exists
                existing = Incident.query.filter_by(incident_number=inc_json.get('incident_number')).first()
                if existing:
                    logger.debug(f"Incident {inc_json.get('incident_number')} already exists, skipping")
                    continue
                
                # Create incident record
                incident = Incident(
                    id=inc_json.get('id', str(uuid.uuid4())),
                    incident_number=inc_json.get('incident_id'),
                    incident_type=IncidentType[inc_json.get('incident_type', 'OTHER').upper()],
                    status=IncidentStatus[inc_json.get('status', 'NEW').upper()],
                    severity=IncidentSeverity[inc_json.get('severity', 'ROUTINE').upper()],
                    priority=IncidentPriority[inc_json.get('priority', 'MEDIUM').upper()],
                    title=inc_json.get('description')[:100] if inc_json.get('description') else None,
                    description=inc_json.get('description'),
                    location=inc_json.get('location', {}).get('facility_name') if inc_json.get('location') else None,
                    latitude=inc_json.get('location', {}).get('coordinates', {}).get('latitude') if inc_json.get('location') else None,
                    longitude=inc_json.get('location', {}).get('coordinates', {}).get('longitude') if inc_json.get('location') else None,
                    affected_population=inc_json.get('severity_indicators', {}).get('population_affected', 0),
                    risk_score=inc_json.get('triage_result', {}).get('risk_score', 0.0) if inc_json.get('triage_result') else 0.0,
                    confidence_level=inc_json.get('triage_result', {}).get('confidence_level') if inc_json.get('triage_result') else None,
                    source=inc_json.get('alert_source'),
                    created_by=inc_json.get('created_by', 'sentinel')
                )
                
                db.session.add(incident)
                count += 1
                
            except Exception as e:
                logger.error(f"Error loading incident {inc_json.get('incident_number')}: {str(e)}")
                continue
        
        db.session.commit()
        logger.info(f"Loaded {count} incidents from JSON")
        return count
        
    except Exception as e:
        logger.error(f"Failed to load incidents: {str(e)}")
        db.session.rollback()
        return 0


def load_historical_incidents_json(data_path: Path) -> int:
    """Load historical incidents from historical_incidents.json"""
    logger.info("Loading historical incidents from JSON...")
    
    try:
        with open(data_path / 'historical_incidents.json', 'r') as f:
            data = json.load(f)
        
        incidents_data = data.get('incidents', [])
        count = 0
        
        for inc_json in incidents_data:
            try:
                # Check if incident already exists
                existing = Incident.query.filter_by(incident_number=inc_json.get('incident_number')).first()
                if existing:
                    logger.debug(f"Historical incident {inc_json.get('incident_number')} already exists, skipping")
                    continue
                
                # Create incident record (same as above but historical)
                incident = Incident(
                    id=inc_json.get('id', str(uuid.uuid4())),
                    incident_number=inc_json.get('incident_number'),
                    incident_type=IncidentType[inc_json.get('incident_type', 'OTHER').upper()],
                    status=IncidentStatus[inc_json.get('status', 'RESOLVED').upper()],
                    severity=IncidentSeverity[inc_json.get('severity', 'ROUTINE').upper()],
                    priority=IncidentPriority[inc_json.get('priority', 'MEDIUM').upper()],
                    title=inc_json.get('title'),
                    description=inc_json.get('description'),
                    location=inc_json.get('location'),
                    latitude=inc_json.get('latitude'),
                    longitude=inc_json.get('longitude'),
                    affected_population=inc_json.get('affected_population', 0),
                    risk_score=inc_json.get('risk_score', 0.0),
                    resolved_at=inc_json.get('resolved_at'),
                    created_by=inc_json.get('created_by', 'sentinel')
                )
                
                db.session.add(incident)
                count += 1
                
            except Exception as e:
                logger.error(f"Error loading historical incident: {str(e)}")
                continue
        
        db.session.commit()
        logger.info(f"Loaded {count} historical incidents from JSON")
        return count
        
    except Exception as e:
        logger.error(f"Failed to load historical incidents: {str(e)}")
        db.session.rollback()
        return 0


def load_all_json_data(app, data_dir: str = None):
    """Load all JSON data files"""

    with app.app_context():
        if data_dir is None:
            import os
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(script_dir))
            data_dir = os.path.join(project_root, 'data')

        data_path = Path(data_dir)

        if not data_path.exists():
            logger.error(f"Data directory not found: {data_path}")
            return
        
        logger.info("=" * 60)
        logger.info("LOADING JSON SAMPLE DATA")
        logger.info("=" * 60)
        
        # Load in order (respecting dependencies)
        results = {}
        
        # 1. Load crews (no dependencies)
        results['crews'] = load_crews_json(data_path)
        
        # 2. Load incidents (no dependencies on crews for sample data)
        results['incidents'] = load_incidents_json(data_path)
        
        # 3. Load historical incidents
        results['historical_incidents'] = load_historical_incidents_json(data_path)
        
        # Summary
        logger.info("=" * 60)
        logger.info("JSON DATA LOADING COMPLETE")
        logger.info("=" * 60)
        for name, count in results.items():
            logger.info(f"  {name}: {count} records loaded")
        logger.info("=" * 60)
        
        return results


if __name__ == '__main__':
    # For standalone execution
    from app import create_app
    
    app = create_app()
    load_all_json_data(app)
