# utils/helpers.py
"""
AEGIS-9 Helper Utilities

General-purpose utility functions for formatting, calculations, and data processing.
Used across all services and API endpoints.

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import json
import re
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional, Tuple, List
from math import radians, cos, sin, asin, sqrt, atan2, degrees
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# DATETIME FORMATTING
# ============================================================================

def format_timestamp(
    dt: Optional[datetime],
    format_type: str = 'iso'
) -> Optional[str]:
    """
    Standardize datetime output formatting.
    
    Args:
        dt: Datetime object to format
        format_type: Output format type
            - 'iso': ISO 8601 format (2025-10-29T14:30:00Z)
            - 'display': Human-readable (Oct 29, 2025 2:30 PM)
            - 'date': Date only (2025-10-29)
            - 'time': Time only (14:30:00)
            - 'timestamp': Unix timestamp
            
    Returns:
        Formatted datetime string or None
        
    Example:
        >>> dt = datetime(2025, 10, 29, 14, 30, 0)
        >>> format_timestamp(dt, 'iso')
        '2025-10-29T14:30:00Z'
        >>> format_timestamp(dt, 'display')
        'Oct 29, 2025 2:30 PM'
    """
    if dt is None:
        return None
    
    if format_type == 'iso':
        # ISO 8601 with UTC indicator
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    
    elif format_type == 'display':
        # Human-readable format
        return dt.strftime('%b %d, %Y %I:%M %p')
    
    elif format_type == 'date':
        # Date only
        return dt.strftime('%Y-%m-%d')
    
    elif format_type == 'time':
        # Time only
        return dt.strftime('%H:%M:%S')
    
    elif format_type == 'timestamp':
        # Unix timestamp
        return str(int(dt.timestamp()))
    
    else:
        # Default to ISO
        return format_timestamp(dt, 'iso')


def parse_timestamp(
    timestamp_str: str,
    default: Optional[datetime] = None
) -> Optional[datetime]:
    """
    Parse various timestamp formats to datetime object.
    
    Args:
        timestamp_str: Timestamp string in various formats
        default: Default value if parsing fails
        
    Returns:
        Datetime object or default
        
    Example:
        >>> parse_timestamp('2025-10-29T14:30:00Z')
        datetime(2025, 10, 29, 14, 30, 0)
    """
    if not timestamp_str:
        return default
    
    try:
        # Handle ISO 8601 with Z suffix
        if isinstance(timestamp_str, str):
            timestamp_str = timestamp_str.replace('Z', '+00:00')
            return datetime.fromisoformat(timestamp_str)
    except (ValueError, AttributeError):
        logger.warning(f"Failed to parse timestamp: {timestamp_str}")
        return default


def get_time_ago(dt: datetime) -> str:
    """
    Get human-readable "time ago" string.
    
    Args:
        dt: Datetime to compare with now
        
    Returns:
        Human-readable string (e.g., "2 hours ago", "just now")
        
    Example:
        >>> dt = datetime.utcnow() - timedelta(hours=2)
        >>> get_time_ago(dt)
        '2 hours ago'
    """
    now = datetime.utcnow()
    if dt.tzinfo is not None:
        now = datetime.now(timezone.utc)
    
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    else:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"


def calculate_duration(
    start: datetime,
    end: datetime,
    unit: str = 'minutes'
) -> float:
    """
    Calculate duration between two datetimes.
    
    Args:
        start: Start datetime
        end: End datetime
        unit: Output unit ('seconds', 'minutes', 'hours', 'days')
        
    Returns:
        Duration in specified unit
    """
    diff = end - start
    seconds = diff.total_seconds()
    
    if unit == 'seconds':
        return seconds
    elif unit == 'minutes':
        return seconds / 60
    elif unit == 'hours':
        return seconds / 3600
    elif unit == 'days':
        return seconds / 86400
    else:
        return seconds / 60  # Default to minutes


# ============================================================================
# GEOGRAPHIC CALCULATIONS
# ============================================================================

def calculate_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    unit: str = 'miles'
) -> float:
    """
    Calculate great-circle distance between two points using Haversine formula.
    
    Used for crew travel time calculations (Tool 31).
    
    Args:
        lat1: Latitude of point 1 (decimal degrees)
        lon1: Longitude of point 1 (decimal degrees)
        lat2: Latitude of point 2 (decimal degrees)
        lon2: Longitude of point 2 (decimal degrees)
        unit: Output unit ('miles', 'km', 'meters')
        
    Returns:
        Distance in specified unit
        
    Example:
        >>> # Distance from San Francisco to Los Angeles
        >>> calculate_distance(37.7749, -122.4194, 34.0522, -118.2437)
        347.43  # miles
    """
    # Convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Earth radius in miles
    earth_radius_miles = 3959
    distance_miles = earth_radius_miles * c
    
    # Convert to requested unit
    if unit == 'miles':
        return distance_miles
    elif unit == 'km':
        return distance_miles * 1.60934
    elif unit == 'meters':
        return distance_miles * 1609.34
    else:
        return distance_miles  # Default to miles


def calculate_travel_time(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    speed_mph: float = 35
) -> Dict[str, Any]:
    """
    Calculate travel time between two points.
    
    Args:
        lat1, lon1: Starting coordinates
        lat2, lon2: Destination coordinates
        speed_mph: Average speed in miles per hour (default: 35 mph urban/suburban)
        
    Returns:
        Dictionary with distance and travel time
        
    Example:
        >>> result = calculate_travel_time(37.7749, -122.4194, 37.7849, -122.4094)
        >>> print(f"{result['travel_time_minutes']} minutes")
    """
    distance_miles = calculate_distance(lat1, lon1, lat2, lon2, 'miles')
    distance_km = distance_miles * 1.60934
    
    travel_hours = distance_miles / speed_mph
    travel_minutes = int(travel_hours * 60)
    
    return {
        'distance_miles': round(distance_miles, 2),
        'distance_km': round(distance_km, 2),
        'travel_time_minutes': travel_minutes,
        'travel_time_hours': round(travel_hours, 2),
        'average_speed_mph': speed_mph
    }


def get_midpoint(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> Tuple[float, float]:
    """
    Calculate midpoint between two coordinates.
    
    Args:
        lat1, lon1: First coordinate
        lat2, lon2: Second coordinate
        
    Returns:
        Tuple of (latitude, longitude) for midpoint
    """
    # Convert to radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    
    dlon = lon2_rad - lon1_rad
    
    # Calculate midpoint
    bx = cos(lat2_rad) * cos(dlon)
    by = cos(lat2_rad) * sin(dlon)
    
    lat_mid = atan2(
        sin(lat1_rad) + sin(lat2_rad),
        sqrt((cos(lat1_rad) + bx)**2 + by**2)
    )
    lon_mid = lon1_rad + atan2(by, cos(lat1_rad) + bx)
    
    # Convert back to degrees
    return (degrees(lat_mid), degrees(lon_mid))


# ============================================================================
# JSON PARSING
# ============================================================================

def parse_json_safely(
    text: str,
    default: Optional[Any] = None
) -> Optional[Dict[str, Any]]:
    """
    Safely parse JSON from text, handling LLM response quirks.
    
    LLMs often include markdown formatting or extra text around JSON.
    This function extracts and parses valid JSON from mixed content.
    
    Args:
        text: Text containing JSON (may include markdown, extra text)
        default: Default value if parsing fails
        
    Returns:
        Parsed JSON dictionary or default value
        
    Example:
        >>> text = '''Here's the JSON:
        ... ```
        ... {"incident": "INC-001", "status": "detected"}
        ... ```
        ... '''
        >>> parse_json_safely(text)
        {'incident': 'INC-001', 'status': 'detected'}
    """
    if not text:
        return default
    
    try:
        # First, try direct parsing
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try to extract JSON from markdown code blocks
    json_pattern = r'``````'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    # Try to find JSON objects without markdown
    json_object_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_object_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    logger.warning(f"Failed to parse JSON from text: {text[:100]}...")
    return default


def extract_json_array(
    text: str,
    default: Optional[List] = None
) -> Optional[List]:
    """
    Extract JSON array from text.
    
    Args:
        text: Text containing JSON array
        default: Default value if extraction fails
        
    Returns:
        Parsed JSON array or default
    """
    if not text:
        return default or []
    
    # Try direct parsing
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass
    
    # Try to extract array from markdown
    array_pattern = r'``````'
    matches = re.findall(array_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            result = json.loads(match)
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            continue
    
    return default or []


# ============================================================================
# DATA FORMATTING
# ============================================================================

def truncate_text(
    text: str,
    max_length: int = 100,
    suffix: str = '...'
) -> str:
    """
    Truncate text to maximum length with suffix.
    
    Args:
        text: Text to truncate
        max_length: Maximum length (including suffix)
        suffix: Suffix to append if truncated
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def format_number(
    number: float,
    decimals: int = 2,
    thousands_separator: bool = True
) -> str:
    """
    Format number with thousands separator and decimals.
    
    Args:
        number: Number to format
        decimals: Number of decimal places
        thousands_separator: Whether to include thousands separator
        
    Returns:
        Formatted number string
        
    Example:
        >>> format_number(1234567.89)
        '1,234,567.89'
    """
    if thousands_separator:
        return f"{number:,.{decimals}f}"
    else:
        return f"{number:.{decimals}f}"


def format_currency(
    amount: float,
    currency: str = 'USD'
) -> str:
    """
    Format currency amount.
    
    Args:
        amount: Amount to format
        currency: Currency code
        
    Returns:
        Formatted currency string
        
    Example:
        >>> format_currency(1234.56)
        '$1,234.56'
    """
    if currency == 'USD':
        return f"${amount:,.2f}"
    elif currency == 'EUR':
        return f"€{amount:,.2f}"
    elif currency == 'GBP':
        return f"£{amount:,.2f}"
    else:
        return f"{currency} {amount:,.2f}"


def format_percentage(
    value: float,
    decimals: int = 1
) -> str:
    """
    Format percentage value.
    
    Args:
        value: Percentage value (e.g., 0.95 for 95%)
        decimals: Number of decimal places
        
    Returns:
        Formatted percentage string
        
    Example:
        >>> format_percentage(0.9542)
        '95.4%'
    """
    return f"{value * 100:.{decimals}f}%"


# ============================================================================
# LIST UTILITIES
# ============================================================================

def chunk_list(
    items: List[Any],
    chunk_size: int
) -> List[List[Any]]:
    """
    Split list into chunks of specified size.
    
    Args:
        items: List to chunk
        chunk_size: Size of each chunk
        
    Returns:
        List of chunks
        
    Example:
        >>> chunk_list([1, 2, 3, 4, 5], 2)
        [[1, 2], [3, 4], [5]]
    """
    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


def flatten_list(nested_list: List[List[Any]]) -> List[Any]:
    """
    Flatten nested list structure.
    
    Args:
        nested_list: Nested list
        
    Returns:
        Flattened list
        
    Example:
        >>> flatten_list([[1, 2], [3, 4], [5]])
        [1, 2, 3, 4, 5]
    """
    return [item for sublist in nested_list for item in sublist]


def deduplicate_list(
    items: List[Any],
    key: Optional[str] = None
) -> List[Any]:
    """
    Remove duplicates from list, preserving order.
    
    Args:
        items: List with potential duplicates
        key: Key function for dict/object comparison
        
    Returns:
        List with duplicates removed
    """
    if not items:
        return []
    
    seen = set()
    result = []
    
    for item in items:
        if key and isinstance(item, dict):
            identifier = item.get(key)
        else:
            identifier = item
        
        if identifier not in seen:
            seen.add(identifier)
            result.append(item)
    
    return result


# ============================================================================
# STRING UTILITIES
# ============================================================================

def generate_incident_number() -> str:
    """
    Generate unique incident number.
    
    Format: INC-YYYY-MMDD-NNN
    
    Returns:
        Incident number string
        
    Example:
        >>> generate_incident_number()
        'INC-2025-1029-001'
    """
    now = datetime.utcnow()
    date_part = now.strftime('%Y-%m%d')
    # In production, sequence number would come from database
    sequence = 1
    return f"INC-{date_part}-{sequence:03d}"


def slugify(text: str) -> str:
    """
    Convert text to URL-friendly slug.
    
    Args:
        text: Text to slugify
        
    Returns:
        Slugified text
        
    Example:
        >>> slugify('Transformer T-47 Failure')
        'transformer-t-47-failure'
    """
    # Convert to lowercase
    text = text.lower()
    # Replace spaces and underscores with hyphens
    text = re.sub(r'[\s_]+', '-', text)
    # Remove non-alphanumeric characters (except hyphens)
    text = re.sub(r'[^a-z0-9-]', '', text)
    # Remove consecutive hyphens
    text = re.sub(r'-+', '-', text)
    # Strip hyphens from ends
    text = text.strip('-')
    return text


# Export all helper functions
__all__ = [
    'format_timestamp',
    'parse_timestamp',
    'get_time_ago',
    'calculate_duration',
    'calculate_distance',
    'calculate_travel_time',
    'get_midpoint',
    'parse_json_safely',
    'extract_json_array',
    'truncate_text',
    'format_number',
    'format_currency',
    'format_percentage',
    'chunk_list',
    'flatten_list',
    'deduplicate_list',
    'generate_incident_number',
    'slugify'
]
