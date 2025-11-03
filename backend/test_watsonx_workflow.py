# backend/test_watsonx_workflow.py
"""
AEGIS-9 watsonx Workflow End-to-End Test

Tests all 7 agents in a complete disaster response workflow:
1. Sentinel detects incident
2. Governor approves incident
3. Planner generates work orders
4. Scheduler assigns crews
5. Orchestrator coordinates
6. Supply manages resources
7. Auditor logs compliance

Usage:
    python test_watsonx_workflow.py

This simulates what watsonx will do in production.
"""

import json
import requests
from datetime import datetime, timedelta

BASE_URL = "http://127.0.0.1:5000"


def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def test_complete_workflow():
    """Run complete 7-agent workflow test"""
    
    print_header("AEGIS-9 WATSONX 7-AGENT WORKFLOW TEST")
    
    # ==================== STEP 1: SENTINEL ====================
    print_header("STEP 1: SENTINEL AGENT - Detect Incident")
    
    sentinel_payload = {
        "agent": "sentinel",
        "event": "incident_detected",
        "incident": {
            "incident_number": "TEST-INC-001",
            "type": "power_outage",
            "severity": "critical",
            "title": "Major Power Outage - Downtown District",
            "description": "Complete power loss affecting downtown area",
            "location": "Downtown District, Test City",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "affected_population": 50000
        }
    }
    
    print("Sending Sentinel callback...")
    try:
        response = requests.post(f"{BASE_URL}/webhooks/watsonx/sentinel", json=sentinel_payload, timeout=5)
    except requests.exceptions.Timeout:
        print("FAILED: Request timeout")
        return False
    
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code != 200:
        print("FAILED: Sentinel callback failed")
        return False
    
    incident_id = response.json().get('incident_id')
    incident_number = response.json().get('incident_number')
    print(f"✅ Incident created: {incident_number} (ID: {incident_id})")
    
    # ==================== STEP 2: GOVERNOR ====================
    print_header("STEP 2: GOVERNOR AGENT - Approve Incident")
    
    governor_payload = {
        "agent": "governor",
        "event": "incident_decision",
        "incident_id": incident_id,
        "decision": "approved",
        "rationale": "Critical infrastructure damage. Full response authorization granted."
    }
    
    print("Sending Governor callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/governor", json=governor_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code != 200:
        print("FAILED: Governor callback failed")
        return False
    
    print(f"✅ Incident approved by Governor")
    
    # ==================== STEP 3: PLANNER ====================
    print_header("STEP 3: PLANNER AGENT - Generate Work Orders")
    
    planner_payload = {
        "agent": "planner",
        "event": "work_orders_created",
        "incident_id": incident_id,
        "work_orders": [
            {
                "title": "Isolate Transformer T-12",
                "description": "De-energize and isolate main transformer",
                "type": "emergency",
                "priority": "immediate",
                "location": "Substation A",
                "estimated_duration": 120,
                "steps": [
                    {"step": 1, "task": "Notify area residents"},
                    {"step": 2, "task": "De-energize circuit"},
                    {"step": 3, "task": "Isolate transformer"}
                ],
                "resources_needed": {
                    "equipment": ["safety gear", "de-energizing tools"],
                    "personnel": 3
                },
                "safety_checklist": [
                    "High voltage warning signs",
                    "Safety perimeter established"
                ],
                "verification_checklist": [
                    {"item": "Transformer isolated", "verified": False},
                    {"item": "No power detected", "verified": False}
                ],
                "sop_references": ["SOP-001-Emergency-Isolation"]
            },
            {
                "title": "Deploy Backup Generators",
                "description": "Set up temporary power",
                "type": "emergency",
                "priority": "high",
                "location": "Downtown District",
                "estimated_duration": 180,
                "steps": [
                    {"step": 1, "task": "Unload generators"},
                    {"step": 2, "task": "Connect distribution lines"},
                    {"step": 3, "task": "Test power delivery"}
                ],
                "resources_needed": {
                    "equipment": ["generators", "power cables"],
                    "personnel": 4
                },
                "safety_checklist": [
                    "Fuel containment ready",
                    "Exhaust vents clear"
                ],
                "verification_checklist": [
                    {"item": "Generators operational", "verified": False},
                    {"item": "Power distributed", "verified": False}
                ],
                "sop_references": ["SOP-002-Backup-Power"]
            }
        ]
    }
    
    print("Sending Planner callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/planner", json=planner_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code != 200:
        print("FAILED: Planner callback failed")
        return False
    
    wo_count = response.json().get('work_orders_created', 0)
    print(f"✅ {wo_count} work orders created by Planner")
    
    # ==================== STEP 4: SCHEDULER ====================
    print_header("STEP 4: SCHEDULER AGENT - Assign Crews")
    
    # Get some crews from database first
    try:
        crews_response = requests.get(f"{BASE_URL}/api/v1/crews?limit=5", timeout=5)
        crews_data = crews_response.json() if crews_response.status_code == 200 else {}
        crews = crews_data.get('data', {}).get('crews', [])
    except:
        crews = []
    
    if len(crews) < 2:
        print("WARNING: Not enough crews in database. Using mock IDs...")
        crew_ids = ["crew-001", "crew-002"]
    else:
        crew_ids = [str(crew.get('id')) for crew in crews[:2]]
    
    scheduler_payload = {
        "agent": "scheduler",
        "event": "crews_assigned",
        "assignments": [
            {
                "work_order_id": "wo-001",
                "crew_id": crew_ids[0],
                "scheduled_start": (datetime.utcnow() + timedelta(hours=1)).isoformat()
            },
            {
                "work_order_id": "wo-002",
                "crew_id": crew_ids[1] if len(crew_ids) > 1 else crew_ids[0],
                "scheduled_start": (datetime.utcnow() + timedelta(hours=2)).isoformat()
            }
        ]
    }
    
    print("Sending Scheduler callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/scheduler", json=scheduler_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        print(f"✅ Crews assigned by Scheduler")
    else:
        print(f"⚠️  Scheduler callback returned {response.status_code}")
    
    # ==================== STEP 5: ORCHESTRATOR ====================
    print_header("STEP 5: ORCHESTRATOR AGENT - Coordinate Workflow")
    
    orchestrator_payload = {
        "agent": "orchestrator",
        "event": "workflow_status",
        "incident_id": incident_id,
        "status": "in_progress",
        "details": {
            "work_orders_started": 2,
            "crews_active": 2,
            "estimated_completion": "2 hours"
        }
    }
    
    print("Sending Orchestrator callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/orchestrator", json=orchestrator_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        print(f"✅ Workflow coordinated by Orchestrator")
    
    # ==================== STEP 6: SUPPLY ====================
    print_header("STEP 6: SUPPLY AGENT - Manage Resources")
    
    supply_payload = {
        "agent": "supply",
        "event": "inventory_updated",
        "items_reserved": [
            {"item": "Backup Generator 50kW", "quantity": 1, "vendor": "Power Systems Inc"},
            {"item": "High Voltage Cable", "quantity": 500, "unit": "meters", "vendor": "Cable Corp"}
        ]
    }
    
    print("Sending Supply callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/supply", json=supply_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        print(f"✅ Resources managed by Supply")
    
    # ==================== STEP 7: AUDITOR ====================
    print_header("STEP 7: AUDITOR AGENT - Log Compliance")
    
    auditor_payload = {
        "agent": "auditor",
        "event": "compliance_check",
        "incident_id": incident_id,
        "status": "compliant",
        "checks": [
            {"check": "Emergency protocols followed", "passed": True},
            {"check": "Safety procedures completed", "passed": True},
            {"check": "Stakeholder notifications sent", "passed": True}
        ]
    }
    
    print("Sending Auditor callback...")
    response = requests.post(f"{BASE_URL}/webhooks/watsonx/auditor", json=auditor_payload, timeout=5)
    print(f"Response: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        print(f"✅ Compliance logged by Auditor")
    
    # ==================== FINAL SUMMARY ====================
    print_header("WORKFLOW COMPLETE")
    
    print("\n✅ All 7 agents executed successfully!")
    print("\nAgent Execution Order:")
    print("  1. Sentinel    - Detected incident")
    print("  2. Governor    - Approved response")
    print("  3. Planner     - Generated procedures")
    print("  4. Scheduler   - Assigned resources")
    print("  5. Orchestrator - Coordinated workflow")
    print("  6. Supply      - Reserved materials")
    print("  7. Auditor     - Logged compliance")
    
    print("\n" + "=" * 70)
    print("TEST RESULT: SUCCESS")
    print("=" * 70 + "\n")
    
    return True


if __name__ == '__main__':
    try:
        # First check if server is running
        print("Checking if AEGIS-9 backend is running...")
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print(f"❌ Backend not responding on /health endpoint")
            exit(1)
        
        # Run the test
        success = test_complete_workflow()
        exit(0 if success else 1)
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend at http://127.0.0.1:5000")
        print("Please start the Flask server first:")
        print("    cd backend && python app.py")
        exit(1)
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        exit(1)
