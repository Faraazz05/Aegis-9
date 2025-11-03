# services/cache_service.py
"""
AEGIS-9 Cache Service

Performance optimization layer for reducing latency in watsonx Orchestrate
tool calls. Implements intelligent caching with TTL management, pattern-based
invalidation, and cache warming strategies.

Implements watsonx Orchestrate Tool 43: Cache Manager
Marked as PRIMARY LATENCY FIX in tool catalog.

Caches:
- SOP search results (Tool 2)
- Crew availability queries (Tool 27)
- Inventory/stock lookups (Tools 32-33)
- Vendor information (Tool 35)
- Travel time calculations (Tool 31)

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
import json
import time
import re
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from collections import OrderedDict
import hashlib

logger = logging.getLogger(__name__)


class CacheService:
    """
    Business logic service for response caching and latency optimization.
    
    Implements in-memory LRU cache with TTL expiration. In production,
    this would integrate with Redis or Memcached for distributed caching.
    
    Features:
    - LRU eviction policy (max 1000 entries)
    - Per-entry TTL with automatic expiration
    - Pattern-based invalidation (wildcards supported)
    - Cache warming for frequently accessed data
    - Hit/miss rate tracking for monitoring
    """
    
    # Cache store (in-memory for prototype)
    _cache: OrderedDict = OrderedDict()
    _cache_metadata: Dict = {}
    
    # Configuration
    MAX_CACHE_SIZE = 1000  # Maximum entries before LRU eviction
    DEFAULT_TTL = 300      # Default TTL: 5 minutes
    
    # Cache statistics
    _stats = {
        'hits': 0,
        'misses': 0,
        'sets': 0,
        'evictions': 0,
        'invalidations': 0
    }
    
    # TTL presets by data type (in seconds)
    TTL_PRESETS = {
        'sop_search': 1800,        # 30 minutes - SOPs rarely change
        'crew_availability': 60,    # 1 minute - availability changes frequently
        'inventory_stock': 300,     # 5 minutes - stock levels moderately dynamic
        'vendor_lookup': 3600,      # 1 hour - vendor data stable
        'travel_time': 600,         # 10 minutes - traffic patterns change
        'work_order': 120,          # 2 minutes - work orders update frequently
        'incident': 60,             # 1 minute - incidents evolve rapidly
        'audit_log': 600,           # 10 minutes - audit logs append-only
        'compliance': 1800          # 30 minutes - compliance rules stable
    }
    
    @staticmethod
    def get_cached_response(
        key: str,
        namespace: Optional[str] = None
    ) -> Optional[Any]:
        """
        Retrieve cached response if available and not expired.
        
        Args:
            key: Cache key
            namespace: Optional namespace prefix (e.g., 'sop', 'crew')
            
        Returns:
            Cached value or None if miss/expired
        """
        # Build full key with namespace
        full_key = f"{namespace}:{key}" if namespace else key
        
        # Check if key exists
        if full_key not in CacheService._cache:
            CacheService._stats['misses'] += 1
            logger.debug(f"Cache MISS: {full_key}")
            return None
        
        # Check TTL expiration
        metadata = CacheService._cache_metadata.get(full_key, {})
        expires_at = metadata.get('expires_at')
        
        if expires_at and datetime.utcnow() > expires_at:
            # Expired - remove from cache
            CacheService._evict_entry(full_key)
            CacheService._stats['misses'] += 1
            logger.debug(f"Cache EXPIRED: {full_key}")
            return None
        
        # Cache hit - move to end (LRU)
        value = CacheService._cache[full_key]
        CacheService._cache.move_to_end(full_key)
        
        CacheService._stats['hits'] += 1
        logger.debug(f"Cache HIT: {full_key}")
        
        # Update access metadata
        metadata['last_accessed'] = datetime.utcnow()
        metadata['access_count'] = metadata.get('access_count', 0) + 1
        
        return value
    
    @staticmethod
    def set_cache(
        key: str,
        value: Any,
        ttl: Optional[int] = None,
        namespace: Optional[str] = None,
        data_type: Optional[str] = None
    ) -> bool:
        """
        Store value in cache with TTL.
        
        Args:
            key: Cache key
            value: Value to cache (must be JSON-serializable)
            ttl: Time-to-live in seconds (uses default if not specified)
            namespace: Optional namespace prefix
            data_type: Data type for automatic TTL selection
            
        Returns:
            True if cached successfully
        """
        # Build full key
        full_key = f"{namespace}:{key}" if namespace else key
        
        # Determine TTL
        if ttl is None:
            if data_type and data_type in CacheService.TTL_PRESETS:
                ttl = CacheService.TTL_PRESETS[data_type]
            else:
                ttl = CacheService.DEFAULT_TTL
        
        # Check cache size and evict if needed
        if len(CacheService._cache) >= CacheService.MAX_CACHE_SIZE:
            # Remove least recently used entry
            lru_key = next(iter(CacheService._cache))
            CacheService._evict_entry(lru_key)
        
        # Calculate expiration time
        expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        # Store value and metadata
        CacheService._cache[full_key] = value
        CacheService._cache_metadata[full_key] = {
            'created_at': datetime.utcnow(),
            'expires_at': expires_at,
            'ttl': ttl,
            'data_type': data_type,
            'namespace': namespace,
            'access_count': 0,
            'size_bytes': CacheService._estimate_size(value)
        }
        
        CacheService._stats['sets'] += 1
        logger.debug(f"Cache SET: {full_key} (TTL={ttl}s)")
        
        return True
    
    @staticmethod
    def invalidate_cache(pattern: str) -> int:
        """
        Invalidate cache entries matching pattern.
        
        Supports wildcards:
        - 'crew:*' - all crew entries
        - '*:availability' - all availability entries
        - 'sop:MA-101:*' - specific SOP and all sections
        
        Args:
            pattern: Pattern to match (supports * wildcard)
            
        Returns:
            Number of entries invalidated
        """
        logger.info(f"Invalidating cache pattern: {pattern}")
        
        # Convert pattern to regex
        regex_pattern = pattern.replace('*', '.*')
        regex = re.compile(f"^{regex_pattern}$")
        
        # Find matching keys
        keys_to_remove = [
            key for key in CacheService._cache.keys()
            if regex.match(key)
        ]
        
        # Remove entries
        for key in keys_to_remove:
            CacheService._evict_entry(key)
        
        count = len(keys_to_remove)
        CacheService._stats['invalidations'] += count
        
        logger.info(f"Invalidated {count} cache entries")
        return count
    
    @staticmethod
    def invalidate_by_data_type(data_type: str) -> int:
        """
        Invalidate all entries of specific data type.
        
        Args:
            data_type: Data type to invalidate (e.g., 'crew_availability')
            
        Returns:
            Number of entries invalidated
        """
        keys_to_remove = [
            key for key, metadata in CacheService._cache_metadata.items()
            if metadata.get('data_type') == data_type
        ]
        
        for key in keys_to_remove:
            CacheService._evict_entry(key)
        
        count = len(keys_to_remove)
        CacheService._stats['invalidations'] += count
        
        logger.info(f"Invalidated {count} '{data_type}' entries")
        return count
    
    @staticmethod
    def warm_up_cache() -> Dict[str, int]:
        """
        Pre-load frequently accessed data into cache.
        
        Warming strategies:
        - Load all SOPs (rarely change, high access)
        - Load available crews (frequently checked)
        - Load inventory catalog (moderately dynamic)
        
        Returns:
            Dictionary with count of warmed entries by type
        """
        logger.info("Starting cache warm-up")
        
        warmed = {
            'sops': 0,
            'crews': 0,
            'inventory': 0
        }
        
        try:
            # Warm up SOPs
            from services.sop_service import SOPService
            
            for sop_id in SOPService.SOP_CATALOG.keys():
                sop = SOPService.get_sop_content(sop_id)
                cache_key = f"sop:{sop_id}"
                CacheService.set_cache(
                    cache_key,
                    sop,
                    namespace='sop',
                    data_type='sop_search'
                )
                warmed['sops'] += 1
            
            # Warm up common SOP searches
            common_queries = [
                'transformer', 'isolation', 'safety', 'lockout',
                'emergency response', 'power restoration', 'crew assignment'
            ]
            
            for query in common_queries:
                results = SOPService.search_sops(query)
                cache_key = CacheService._generate_hash(f"sop_search:{query}")
                CacheService.set_cache(
                    cache_key,
                    results,
                    namespace='sop',
                    data_type='sop_search'
                )
            
            logger.info(
                f"Cache warm-up complete: "
                f"{warmed['sops']} SOPs, "
                f"{len(common_queries)} searches"
            )
            
        except Exception as e:
            logger.error(f"Cache warm-up error: {str(e)}")
        
        return warmed
    
    @staticmethod
    def clear_cache(namespace: Optional[str] = None) -> int:
        """
        Clear all cache entries or specific namespace.
        
        Args:
            namespace: Optional namespace to clear (clears all if None)
            
        Returns:
            Number of entries cleared
        """
        if namespace:
            return CacheService.invalidate_cache(f"{namespace}:*")
        else:
            count = len(CacheService._cache)
            CacheService._cache.clear()
            CacheService._cache_metadata.clear()
            logger.info(f"Cleared all cache: {count} entries")
            return count
    
    @staticmethod
    def get_cache_stats() -> Dict[str, Any]:
        """
        Get cache performance statistics.
        
        Returns:
            Dictionary with cache metrics
        """
        total_requests = CacheService._stats['hits'] + CacheService._stats['misses']
        hit_rate = (
            CacheService._stats['hits'] / total_requests * 100
            if total_requests > 0
            else 0
        )
        
        # Calculate cache size
        total_size_bytes = sum(
            metadata.get('size_bytes', 0)
            for metadata in CacheService._cache_metadata.values()
        )
        
        # Group by data type
        by_data_type = {}
        for metadata in CacheService._cache_metadata.values():
            data_type = metadata.get('data_type', 'unknown')
            by_data_type[data_type] = by_data_type.get(data_type, 0) + 1
        
        return {
            'entries': len(CacheService._cache),
            'max_size': CacheService.MAX_CACHE_SIZE,
            'utilization_percent': round(
                len(CacheService._cache) / CacheService.MAX_CACHE_SIZE * 100, 2
            ),
            'total_size_bytes': total_size_bytes,
            'total_size_mb': round(total_size_bytes / (1024 * 1024), 2),
            'hits': CacheService._stats['hits'],
            'misses': CacheService._stats['misses'],
            'sets': CacheService._stats['sets'],
            'evictions': CacheService._stats['evictions'],
            'invalidations': CacheService._stats['invalidations'],
            'hit_rate_percent': round(hit_rate, 2),
            'by_data_type': by_data_type
        }
    
    @staticmethod
    def get_cached_entries(
        namespace: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List cached entries with metadata.
        
        Args:
            namespace: Optional namespace filter
            limit: Maximum entries to return
            
        Returns:
            List of cache entry details
        """
        entries = []
        
        for key, value in list(CacheService._cache.items())[:limit]:
            if namespace and not key.startswith(f"{namespace}:"):
                continue
            
            metadata = CacheService._cache_metadata.get(key, {})
            
            # Calculate time until expiration
            expires_at = metadata.get('expires_at')
            ttl_remaining = None
            if expires_at:
                delta = expires_at - datetime.utcnow()
                ttl_remaining = int(delta.total_seconds())
            
            entries.append({
                'key': key,
                'data_type': metadata.get('data_type'),
                'namespace': metadata.get('namespace'),
                'created_at': metadata.get('created_at').isoformat() if metadata.get('created_at') else None,
                'expires_at': expires_at.isoformat() if expires_at else None,
                'ttl_remaining_seconds': ttl_remaining,
                'access_count': metadata.get('access_count', 0),
                'size_bytes': metadata.get('size_bytes', 0)
            })
        
        return entries
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    @staticmethod
    def _evict_entry(key: str):
        """Remove entry from cache."""
        if key in CacheService._cache:
            del CacheService._cache[key]
        if key in CacheService._cache_metadata:
            del CacheService._cache_metadata[key]
        CacheService._stats['evictions'] += 1
    
    @staticmethod
    def _estimate_size(value: Any) -> int:
        """Estimate memory size of cached value in bytes."""
        try:
            # Serialize to JSON to estimate size
            json_str = json.dumps(value)
            return len(json_str.encode('utf-8'))
        except:
            # Fallback estimate
            return 1024  # 1KB default
    
    @staticmethod
    def _generate_hash(text: str) -> str:
        """Generate hash for cache key."""
        return hashlib.md5(text.encode('utf-8')).hexdigest()[:16]
    
    @staticmethod
    def cleanup_expired() -> int:
        """
        Remove expired entries from cache.
        
        Should be called periodically by background job.
        
        Returns:
            Number of expired entries removed
        """
        now = datetime.utcnow()
        expired_keys = [
            key for key, metadata in CacheService._cache_metadata.items()
            if metadata.get('expires_at') and metadata['expires_at'] < now
        ]
        
        for key in expired_keys:
            CacheService._evict_entry(key)
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)


# Convenience decorators for caching function results
def cached(ttl: Optional[int] = None, namespace: Optional[str] = None, data_type: Optional[str] = None):
    """
    Decorator to cache function results.
    
    Usage:
        @cached(ttl=300, namespace='sop', data_type='sop_search')
        def search_sops(query):
            # expensive operation
            return results
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key_parts = [func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            key = CacheService._generate_hash(':'.join(key_parts))
            
            # Try to get from cache
            cached_result = CacheService.get_cached_response(key, namespace)
            if cached_result is not None:
                return cached_result
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            CacheService.set_cache(key, result, ttl, namespace, data_type)
            
            return result
        
        return wrapper
    return decorator


# Export service class and decorator
__all__ = ['CacheService', 'cached']
