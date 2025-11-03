# utils/validators.py
"""
AEGIS-9 Validation Utilities

Input validation functions for data integrity and security.
Validates incidents, work orders, crew data, and API inputs.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from uuid import UUID


class ValidationError(Exception):
    """Custom exception for validation failures."""
    pass


# ============================================================================
# INCIDENT VALIDATION
# ============================================================================

def validate_incident_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate incident creation data.
    
    Args:
        data: Incident data dictionary
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
        
    Example:
        result = validate_incident_data({
            'title': 'Transformer overheating',
            'incident_type': 'equipment_failure',
            'severity': 'priority',
            'location': 'Substation A'
        })
        
        if not result['valid']:
            print(result['errors'])
    """
    errors = []
    
    # Required fields
    required_fields = [
        'title',
        'incident_type',
        'severity',
        'location'
    ]
    
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
        elif not data[field]:
            errors.append(f"Field cannot be empty: {field}")
    
    # Validate incident type
    valid_incident_types = [
        'power_outage',
        'equipment_failure',
        'transformer_failure',
        'substation_failure',
        'line_damage',
        'fire',
        'flood',
        'storm',
        'earthquake',
        'cyber_incident',
        'infrastructure_failure',
        'other'
    ]
    
    if 'incident_type' in data and data['incident_type']:
        if data['incident_type'] not in valid_incident_types:
            errors.append(
                f"Invalid incident_type: {data['incident_type']}. "
                f"Must be one of: {', '.join(valid_incident_types)}"
            )
    
    # Validate severity
    valid_severities = ['immediate', 'priority', 'routine']
    
    if 'severity' in data and data['severity']:
        if data['severity'] not in valid_severities:
            errors.append(
                f"Invalid severity: {data['severity']}. "
                f"Must be one of: {', '.join(valid_severities)}"
            )
    
    # Validate priority
    if 'priority' in data and data['priority']:
        valid_priorities = ['immediate', 'high', 'medium', 'low']
        if data['priority'] not in valid_priorities:
            errors.append(
                f"Invalid priority: {data['priority']}. "
                f"Must be one of: {', '.join(valid_priorities)}"
            )
    
    # Validate title length
    if 'title' in data and data['title']:
        if len(data['title']) < 5:
            errors.append("Title must be at least 5 characters")
        if len(data['title']) > 200:
            errors.append("Title cannot exceed 200 characters")
    
    # Validate description length
    if 'description' in data and data['description']:
        if len(data['description']) > 2000:
            errors.append("Description cannot exceed 2000 characters")
    
    # Validate affected population
    if 'affected_population' in data:
        try:
            affected = int(data['affected_population'])
            if affected < 0:
                errors.append("Affected population cannot be negative")
            if affected > 10000000:
                errors.append("Affected population seems unrealistic (>10M)")
        except (ValueError, TypeError):
            errors.append("Affected population must be a valid integer")
    
    # Validate coordinates if provided
    if 'latitude' in data and data['latitude'] is not None:
        try:
            lat = float(data['latitude'])
            if lat < -90 or lat > 90:
                errors.append("Latitude must be between -90 and 90")
        except (ValueError, TypeError):
            errors.append("Latitude must be a valid number")
    
    if 'longitude' in data and data['longitude'] is not None:
        try:
            lon = float(data['longitude'])
            if lon < -180 or lon > 180:
                errors.append("Longitude must be between -180 and 180")
        except (ValueError, TypeError):
            errors.append("Longitude must be a valid number")
    
    # Validate source
    if 'source' in data and data['source']:
        valid_sources = [
            'scada', 'call', 'mobile_app', 'sensor', 
            'manual', 'public_report', 'social_media', 'other'
        ]
        if data['source'] not in valid_sources:
            errors.append(
                f"Invalid source: {data['source']}. "
                f"Must be one of: {', '.join(valid_sources)}"
            )
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


# ============================================================================
# WORK ORDER VALIDATION
# ============================================================================

def validate_work_order_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate work order creation data.
    
    Args:
        data: Work order data dictionary
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    warnings = []
    
    # Title validation
    if 'title' in data and data['title']:
        if len(data['title']) < 5:
            errors.append("Title must be at least 5 characters")
        if len(data['title']) > 200:
            errors.append("Title cannot exceed 200 characters")
    
    # Validate estimated duration
    if 'estimated_duration' in data and data['estimated_duration'] is not None:
        try:
            duration = int(data['estimated_duration'])
            if duration <= 0:
                errors.append("Estimated duration must be positive")
            if duration > 1440:  # 24 hours
                warnings.append("Estimated duration exceeds 24 hours")
        except (ValueError, TypeError):
            errors.append("Estimated duration must be a valid integer (minutes)")
    
    # Validate steps structure
    if 'steps' in data and data['steps']:
        if not isinstance(data['steps'], list):
            errors.append("Steps must be a list")
        else:
            for i, step in enumerate(data['steps']):
                if not isinstance(step, dict):
                    errors.append(f"Step {i+1} must be a dictionary")
                    continue
                
                # Check required step fields
                if 'step_number' not in step:
                    errors.append(f"Step {i+1} missing step_number")
                if 'action' not in step:
                    errors.append(f"Step {i+1} missing action description")
                
                # Validate step duration
                if 'duration' in step:
                    try:
                        step_duration = int(step['duration'])
                        if step_duration <= 0:
                            errors.append(f"Step {i+1} duration must be positive")
                    except (ValueError, TypeError):
                        errors.append(f"Step {i+1} duration must be integer")
    
    # Validate resources structure
    if 'resources_needed' in data and data['resources_needed']:
        if not isinstance(data['resources_needed'], dict):
            errors.append("Resources must be a dictionary")
        else:
            resources = data['resources_needed']
            
            # Validate crew requirements
            if 'crew' in resources:
                if not isinstance(resources['crew'], dict):
                    errors.append("Crew resources must be a dictionary")
                else:
                    if 'estimated_crew_size' in resources['crew']:
                        try:
                            crew_size = int(resources['crew']['estimated_crew_size'])
                            if crew_size <= 0:
                                errors.append("Crew size must be positive")
                            if crew_size > 20:
                                warnings.append("Crew size exceeds typical limits (>20)")
                        except (ValueError, TypeError):
                            errors.append("Crew size must be integer")
            
            # Validate equipment list
            if 'equipment' in resources:
                if not isinstance(resources['equipment'], list):
                    errors.append("Equipment must be a list")
            
            # Validate materials list
            if 'materials' in resources:
                if not isinstance(resources['materials'], list):
                    errors.append("Materials must be a list")
    
    # Validate safety checklist
    if 'safety_checklist' in data and data['safety_checklist']:
        if not isinstance(data['safety_checklist'], dict):
            errors.append("Safety checklist must be a dictionary")
    
    # Validate required qualifications
    if 'required_qualifications' in data and data['required_qualifications']:
        if not isinstance(data['required_qualifications'], list):
            errors.append("Required qualifications must be a list")
        else:
            qual_result = validate_crew_skills(data['required_qualifications'])
            if not qual_result['valid']:
                errors.extend(qual_result['errors'])
    
    # Validate hazards
    if 'hazards_identified' in data and data['hazards_identified']:
        if not isinstance(data['hazards_identified'], list):
            errors.append("Hazards must be a list")
        else:
            valid_hazards = [
                'electrical', 'heights', 'confined_space', 'chemical',
                'fire', 'explosion', 'traffic', 'weather', 'other'
            ]
            for hazard in data['hazards_identified']:
                if hazard not in valid_hazards:
                    warnings.append(f"Unusual hazard type: {hazard}")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }


# ============================================================================
# CREW & SKILL VALIDATION
# ============================================================================

def validate_crew_skills(skills_list: List[str]) -> Dict[str, Any]:
    """
    Validate crew skills/qualifications against allowed values.
    
    Args:
        skills_list: List of skill identifiers
        
    Returns:
        Validation result with 'valid' boolean and 'errors' list
    """
    errors = []
    
    if not isinstance(skills_list, list):
        errors.append("Skills must be provided as a list")
        return {'valid': False, 'errors': errors}
    
    # Comprehensive list of valid skills/certifications
    valid_skills = [
        # Electrical
        'electrical',
        'electrician',
        'electrician_license',
        'lv_qualified',  # Low voltage
        'mv_qualified',  # Medium voltage (1-35kV)
        'hv_qualified',  # High voltage (>35kV)
        'lineman',
        'cable_jointing',
        'transformer_maintenance',
        'substation_work',
        'protection_relay',
        
        # Mechanical
        'mechanical',
        'mechanic',
        'hvac',
        'plumbing',
        'welding',
        'fabrication',
        
        # Safety & Emergency
        'first_aid',
        'cpr',
        'confined_space',
        'hot_work_permit',
        'fall_protection',
        'rescue_operations',
        
        # Equipment Operation
        'crane_operator',
        'forklift_operator',
        'bucket_truck',
        'excavator',
        'boom_lift',
        
        # Technical
        'scada',
        'gis',  # Geographic Information Systems
        'control_systems',
        'instrumentation',
        'network_engineer',
        'telecommunications',
        
        # Management & Coordination
        'crew_chief',
        'supervisor',
        'project_manager',
        'coordination',
        'logistics',
        'incident_commander',
        
        # Specialized
        'underground_cable',
        'overhead_line',
        'energized_work',
        'tree_trimming',
        'damage_assessment',
        'restoration_specialist',
        
        # Emergency Response
        'emergency_response',
        'disaster_recovery',
        'mutual_aid',
        'storm_restoration',
        
        # Other
        'cdl_license',  # Commercial driver's license
        'hazmat',
        'environmental_compliance',
        'quality_control'
    ]
    
    invalid_skills = []
    for skill in skills_list:
        if skill not in valid_skills:
            invalid_skills.append(skill)
    
    if invalid_skills:
        errors.append(
            f"Invalid skills: {', '.join(invalid_skills)}. "
            f"Must be from recognized skill set."
        )
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'invalid_skills': invalid_skills,
        'valid_count': len(skills_list) - len(invalid_skills)
    }


# ============================================================================
# UUID VALIDATION
# ============================================================================

def validate_uuid(uuid_string: Any) -> UUID:
    """
    Validate and convert string to UUID.
    
    Args:
        uuid_string: UUID string or UUID object
        
    Returns:
        UUID object
        
    Raises:
        ValueError: If UUID is invalid
    """
    if isinstance(uuid_string, UUID):
        return uuid_string
    
    try:
        return UUID(str(uuid_string))
    except (ValueError, AttributeError, TypeError):
        raise ValueError(f"Invalid UUID: {uuid_string}")


# ============================================================================
# DATETIME VALIDATION
# ============================================================================

def validate_datetime(dt_string: str) -> datetime:
    """
    Validate and parse ISO datetime string.
    
    Args:
        dt_string: ISO 8601 datetime string
        
    Returns:
        datetime object
        
    Raises:
        ValueError: If datetime format is invalid
    """
    try:
        # Handle both with and without 'Z' suffix
        dt_string = dt_string.replace('Z', '+00:00')
        return datetime.fromisoformat(dt_string)
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid datetime format: {dt_string}. Use ISO 8601 format.")


# ============================================================================
# COORDINATE VALIDATION
# ============================================================================

def validate_coordinates(
    latitude: float,
    longitude: float
) -> Tuple[bool, Optional[str]]:
    """
    Validate geographic coordinates.
    
    Args:
        latitude: Latitude value
        longitude: Longitude value
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        lat = float(latitude)
        lon = float(longitude)
        
        if lat < -90 or lat > 90:
            return False, f"Latitude {lat} out of range [-90, 90]"
        
        if lon < -180 or lon > 180:
            return False, f"Longitude {lon} out of range [-180, 180]"
        
        return True, None
        
    except (ValueError, TypeError):
        return False, "Coordinates must be valid numbers"


# ============================================================================
# EMAIL VALIDATION
# ============================================================================

def validate_email(email: str) -> bool:
    """
    Validate email address format.
    
    Args:
        email: Email address string
        
    Returns:
        True if valid, False otherwise
    """
    if not email:
        return False
    
    # Simple regex for email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


# ============================================================================
# PHONE NUMBER VALIDATION
# ============================================================================

def validate_phone_number(phone: str) -> bool:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number string
        
    Returns:
        True if valid format, False otherwise
    """
    if not phone:
        return False
    
    # Remove common formatting characters
    cleaned = re.sub(r'[\s\-\(\)\.]', '', phone)
    
    # Check if it's a valid phone number (10-15 digits, may start with +)
    pattern = r'^\+?[1-9]\d{9,14}$'
    return re.match(pattern, cleaned) is not None


# ============================================================================
# COST VALIDATION
# ============================================================================

def validate_cost(cost: Any) -> Tuple[bool, Optional[str]]:
    """
    Validate cost/price value.
    
    Args:
        cost: Cost value
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        cost_value = float(cost)
        
        if cost_value < 0:
            return False, "Cost cannot be negative"
        
        if cost_value > 10000000:  # $10M
            return False, "Cost exceeds reasonable limit ($10M)"
        
        return True, None
        
    except (ValueError, TypeError):
        return False, "Cost must be a valid number"


# ============================================================================
# SANITIZATION
# ============================================================================

def sanitize_string(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input string.
    
    Args:
        text: Input string
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    if not text:
        return ""
    
    # Convert to string and strip whitespace
    text = str(text).strip()
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    return text


# Export all validation functions
__all__ = [
    'ValidationError',
    'validate_incident_data',
    'validate_work_order_data',
    'validate_crew_skills',
    'validate_uuid',
    'validate_datetime',
    'validate_coordinates',
    'validate_email',
    'validate_phone_number',
    'validate_cost',
    'sanitize_string'
]
