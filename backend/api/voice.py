# api/voice.py
"""
AEGIS-9 Voice API

REST endpoints for ElevenLabs Text-to-Speech integration.
Provides audio synthesis for incident summaries, work order briefings,
and emergency notifications for accessibility and mobile dispatch.

Primary Use Cases:
- Incident summary audio for field crews
- Work order safety briefings
- Emergency announcements
- Accessibility for visually impaired operators

Author: AEGIS-9 Development Team
Version: 1.0.0
"""

import logging
import os
import hashlib
from flask import Blueprint, request, jsonify, send_file, Response
from typing import Dict, Any
import requests
from io import BytesIO
from datetime import datetime

from models.incident import Incident
from models.work_order import WorkOrder
from services.cache_service import CacheService

logger = logging.getLogger(__name__)

# Create blueprint
bp = Blueprint('voice', __name__)

# ElevenLabs Configuration
ELEVENLABS_API_KEY = os.environ.get('ELEVENLABS_API_KEY', '')  # Read from environment
ELEVENLABS_API_URL = 'https://api.elevenlabs.io/v1/text-to-speech'
DEFAULT_VOICE_ID = 'EXAVITQu4vr4xnSDxMaL'  # Professional male voice (Adam)

# Voice profiles for different use cases
VOICE_PROFILES = {
    'professional': {
        'voice_id': 'EXAVITQu4vr4xnSDxMaL',  # Adam - Professional male
        'description': 'Clear, professional male voice for incident reports'
    },
    'emergency': {
        'voice_id': '21m00Tcm4TlvDq8ikWAM',  # Rachel - Clear female
        'description': 'Authoritative female voice for emergency notifications'
    },
    'briefing': {
        'voice_id': 'pNInz6obpgDQGcFmaJgB',  # Bella - Warm female
        'description': 'Warm, clear voice for safety briefings'
    }
}


# ============================================================================
# TEXT-TO-SPEECH ENDPOINTS
# ============================================================================

@bp.route('/synthesize', methods=['POST'])
def synthesize_text_to_speech():
    """
    Convert text to speech using ElevenLabs API.
    
    POST /api/v1/voice/synthesize
    
    Request Body:
    {
        "text": "Incident INC-2025-1029-001: Transformer T-47 overheating detected...",
        "voice": "professional",  # optional: professional|emergency|briefing
        "voice_id": "custom_voice_id",  # optional: override voice
        "model_id": "eleven_monolingual_v1",  # optional
        "stability": 0.5,  # optional: 0-1, voice consistency
        "similarity_boost": 0.75,  # optional: 0-1, clarity vs stability
        "style": 0.0,  # optional: 0-1, exaggeration
        "use_speaker_boost": true  # optional: enhance voice clarity
    }
    
    Response:
    - Content-Type: audio/mpeg
    - Binary audio file (MP3)
    
    Or on error:
    {
        "success": false,
        "error": "Error message"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': 'text field is required'
            }), 400
        
        text = data['text']
        
        # Check API key
        if not ELEVENLABS_API_KEY:
            logger.warning("ElevenLabs API key not configured")
            return jsonify({
                'success': False,
                'error': 'ElevenLabs API key not configured. Set ELEVENLABS_API_KEY environment variable.'
            }), 503
        
        # Select voice
        voice_profile = data.get('voice', 'professional')
        voice_id = data.get('voice_id')
        
        if not voice_id:
            if voice_profile in VOICE_PROFILES:
                voice_id = VOICE_PROFILES[voice_profile]['voice_id']
            else:
                voice_id = DEFAULT_VOICE_ID
        
        # Check cache
        cache_key = hashlib.md5(f"{text}:{voice_id}".encode()).hexdigest()
        cached_audio = CacheService.get_cached_response(
            cache_key,
            namespace='voice'
        )
        
        if cached_audio:
            logger.info(f"Voice synthesis cache hit")
            return Response(
                cached_audio,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': 'inline; filename="speech.mp3"',
                    'X-Cache': 'HIT'
                }
            )
        
        # ElevenLabs API request
        url = f"{ELEVENLABS_API_URL}/{voice_id}"
        
        headers = {
            'Accept': 'audio/mpeg',
            'Content-Type': 'application/json',
            'xi-api-key': ELEVENLABS_API_KEY
        }
        
        payload = {
            'text': text,
            'model_id': data.get('model_id', 'eleven_monolingual_v1'),
            'voice_settings': {
                'stability': data.get('stability', 0.5),
                'similarity_boost': data.get('similarity_boost', 0.75),
                'style': data.get('style', 0.0),
                'use_speaker_boost': data.get('use_speaker_boost', True)
            }
        }
        
        logger.info(f"Synthesizing speech: {len(text)} chars, voice={voice_id}")
        
        # Call ElevenLabs API
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            audio_content = response.content
            
            # Cache audio (10 minute TTL)
            CacheService.set_cache(
                cache_key,
                audio_content,
                ttl=600,
                namespace='voice'
            )
            
            logger.info(f"Speech synthesized successfully: {len(audio_content)} bytes")
            
            return Response(
                audio_content,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': 'inline; filename="speech.mp3"',
                    'X-Cache': 'MISS'
                }
            )
        else:
            error_msg = f"ElevenLabs API error: {response.status_code}"
            try:
                error_detail = response.json()
                error_msg += f" - {error_detail.get('detail', {}).get('message', '')}"
            except:
                pass
            
            logger.error(error_msg)
            return jsonify({
                'success': False,
                'error': error_msg
            }), response.status_code
        
    except requests.exceptions.Timeout:
        logger.error("ElevenLabs API timeout")
        return jsonify({
            'success': False,
            'error': 'Text-to-speech request timed out'
        }), 504
        
    except Exception as e:
        logger.error(f"Error synthesizing speech: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# INCIDENT AUDIO ENDPOINTS
# ============================================================================

@bp.route('/incident/<incident_id>', methods=['GET'])
def synthesize_incident_summary(incident_id: str):
    """
    Generate audio summary for incident.
    
    GET /api/v1/voice/incident/{incident_id}
    
    Query Parameters:
    - voice: professional|emergency|briefing (optional, default: professional)
    - include_work_orders: true|false (optional, default: false)
    
    Response:
    - Content-Type: audio/mpeg
    - Binary audio file with incident summary
    """
    try:
        # Get incident
        incident = Incident.query.get(incident_id)
        if not incident:
            return jsonify({
                'success': False,
                'error': 'Incident not found'
            }), 404
        
        voice_profile = request.args.get('voice', 'professional')
        include_work_orders = request.args.get('include_work_orders', 'false').lower() == 'true'
        
        # Generate incident summary text
        summary_text = _generate_incident_summary_text(incident, include_work_orders)
        
        # Check cache
        cache_key = hashlib.md5(
            f"{incident_id}:{voice_profile}:{include_work_orders}".encode()
        ).hexdigest()
        
        cached_audio = CacheService.get_cached_response(
            cache_key,
            namespace='voice'
        )
        
        if cached_audio:
            logger.info(f"Incident audio cache hit: {incident.incident_number}")
            return Response(
                cached_audio,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': f'inline; filename="{incident.incident_number}_summary.mp3"',
                    'X-Cache': 'HIT'
                }
            )
        
        # Synthesize speech
        if not ELEVENLABS_API_KEY:
            return jsonify({
                'success': False,
                'error': 'ElevenLabs API key not configured'
            }), 503
        
        voice_id = VOICE_PROFILES.get(voice_profile, {}).get(
            'voice_id',
            DEFAULT_VOICE_ID
        )
        
        url = f"{ELEVENLABS_API_URL}/{voice_id}"
        
        headers = {
            'Accept': 'audio/mpeg',
            'Content-Type': 'application/json',
            'xi-api-key': ELEVENLABS_API_KEY
        }
        
        payload = {
            'text': summary_text,
            'model_id': 'eleven_monolingual_v1',
            'voice_settings': {
                'stability': 0.5,
                'similarity_boost': 0.75,
                'use_speaker_boost': True
            }
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            audio_content = response.content
            
            # Cache audio
            CacheService.set_cache(
                cache_key,
                audio_content,
                ttl=600,
                namespace='voice'
            )
            
            logger.info(f"Incident audio synthesized: {incident.incident_number}")
            
            return Response(
                audio_content,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': f'inline; filename="{incident.incident_number}_summary.mp3"',
                    'X-Cache': 'MISS'
                }
            )
        else:
            logger.error(f"ElevenLabs API error: {response.status_code}")
            return jsonify({
                'success': False,
                'error': f'Speech synthesis failed: {response.status_code}'
            }), response.status_code
        
    except Exception as e:
        logger.error(f"Error generating incident audio: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@bp.route('/work-order/<work_order_id>/briefing', methods=['GET'])
def synthesize_work_order_briefing(work_order_id: str):
    """
    Generate audio safety briefing for work order.
    
    GET /api/v1/voice/work-order/{work_order_id}/briefing
    
    Query Parameters:
    - voice: briefing|professional (optional, default: briefing)
    
    Response:
    - Content-Type: audio/mpeg
    - Binary audio file with safety briefing
    """
    try:
        # Get work order
        work_order = WorkOrder.query.get(work_order_id)
        if not work_order:
            return jsonify({
                'success': False,
                'error': 'Work order not found'
            }), 404
        
        voice_profile = request.args.get('voice', 'briefing')
        
        # Generate briefing text
        briefing_text = _generate_work_order_briefing_text(work_order)
        
        # Check cache
        cache_key = hashlib.md5(
            f"{work_order_id}:{voice_profile}".encode()
        ).hexdigest()
        
        cached_audio = CacheService.get_cached_response(
            cache_key,
            namespace='voice'
        )
        
        if cached_audio:
            logger.info(f"Work order briefing cache hit: {work_order.work_order_number}")
            return Response(
                cached_audio,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': f'inline; filename="{work_order.work_order_number}_briefing.mp3"',
                    'X-Cache': 'HIT'
                }
            )
        
        # Synthesize speech (same logic as incident summary)
        if not ELEVENLABS_API_KEY:
            return jsonify({
                'success': False,
                'error': 'ElevenLabs API key not configured'
            }), 503
        
        voice_id = VOICE_PROFILES.get(voice_profile, {}).get(
            'voice_id',
            DEFAULT_VOICE_ID
        )
        
        url = f"{ELEVENLABS_API_URL}/{voice_id}"
        
        headers = {
            'Accept': 'audio/mpeg',
            'Content-Type': 'application/json',
            'xi-api-key': ELEVENLABS_API_KEY
        }
        
        payload = {
            'text': briefing_text,
            'model_id': 'eleven_monolingual_v1',
            'voice_settings': {
                'stability': 0.6,
                'similarity_boost': 0.8,
                'use_speaker_boost': True
            }
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            audio_content = response.content
            
            # Cache audio
            CacheService.set_cache(
                cache_key,
                audio_content,
                ttl=600,
                namespace='voice'
            )
            
            logger.info(f"Work order briefing synthesized: {work_order.work_order_number}")
            
            return Response(
                audio_content,
                mimetype='audio/mpeg',
                headers={
                    'Content-Disposition': f'inline; filename="{work_order.work_order_number}_briefing.mp3"',
                    'X-Cache': 'MISS'
                }
            )
        else:
            logger.error(f"ElevenLabs API error: {response.status_code}")
            return jsonify({
                'success': False,
                'error': f'Speech synthesis failed: {response.status_code}'
            }), response.status_code
        
    except Exception as e:
        logger.error(f"Error generating work order briefing: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


# ============================================================================
# VOICE PROFILE MANAGEMENT
# ============================================================================

@bp.route('/voices', methods=['GET'])
def list_available_voices():
    """
    List available voice profiles.
    
    GET /api/v1/voice/voices
    
    Response:
    {
        "success": true,
        "voices": {
            "professional": {
                "voice_id": "EXAVITQu4vr4xnSDxMaL",
                "description": "Clear, professional male voice for incident reports"
            },
            ...
        }
    }
    """
    return jsonify({
        'success': True,
        'voices': VOICE_PROFILES
    }), 200


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _generate_incident_summary_text(
    incident: Incident,
    include_work_orders: bool = False
) -> str:
    """Generate human-readable incident summary for TTS."""
    
    text = f"Incident {incident.incident_number}. "
    text += f"Title: {incident.title}. "
    text += f"Severity: {incident.severity.value}. "
    text += f"Priority: {incident.priority.value}. "
    
    text += f"Description: {incident.description}. "
    
    text += f"Location: {incident.location}. "
    text += f"Affected population: {incident.affected_population} customers. "
    
    text += f"Detected at {incident.detected_at.strftime('%I:%M %p')}. "
    text += f"Source: {incident.source}. "
    
    if incident.risk_score:
        text += f"Risk score: {incident.risk_score} out of 100. "
    
    if include_work_orders and incident.work_orders:
        text += f"{incident.work_orders_count} work orders created. "
    
    return text


def _generate_work_order_briefing_text(work_order: WorkOrder) -> str:
    """Generate safety briefing text for work order."""
    
    text = f"Work order {work_order.work_order_number}. "
    text += f"Safety briefing. "
    
    text += f"Title: {work_order.title}. "
    text += f"Priority: {work_order.priority.value}. "
    text += f"Safety level: {work_order.safety_level.value}. "
    
    text += f"Location: {work_order.location}. "
    
    if work_order.estimated_duration:
        hours = work_order.estimated_duration // 60
        minutes = work_order.estimated_duration % 60
        text += f"Estimated duration: {hours} hours and {minutes} minutes. "
    
    # Safety hazards
    if work_order.hazards_identified:
        text += "Identified hazards: "
        text += ", ".join(work_order.hazards_identified) + ". "
    
    # Required PPE
    if work_order.safety_checklist and 'required_ppe' in work_order.safety_checklist:
        text += "Required personal protective equipment: "
        ppe_items = [
            item.get('item', '') 
            for item in work_order.safety_checklist['required_ppe']
        ]
        text += ", ".join(ppe_items) + ". "
    
    # Hazard warnings
    if work_order.safety_checklist and 'hazard_warnings' in work_order.safety_checklist:
        text += "Hazard warnings: "
        text += " ".join(work_order.safety_checklist['hazard_warnings']) + " "
    
    text += "Follow all safety procedures. End of briefing."
    
    return text


# Export blueprint
__all__ = ['bp']
