w"""
Quick test to verify the log_interaction endpoint returns interaction_id
"""
import requests
import json

API_BASE = "http://localhost:8000"

# Test data
test_interaction = {
    "hcpName": "Dr. Test User",
    "interactionType": "Meeting",
    "date": "2026-02-15",
    "time": "10:00",
    "attendees": "",
    "topicsDiscussed": "Discussed product benefits",
    "sentiment": "Positive",
    "materialsShared": [],
    "samplesDistributed": [],
    "outcomes": "HCP interested",
    "followUpActions": "Send brochure"
}

print("Testing POST /api/interactions/log endpoint...")
print(f"Sending data: {json.dumps(test_interaction, indent=2)}")
print()

try:
    response = requests.post(
        f"{API_BASE}/api/interactions/log",
        headers={"Content-Type": "application/json"},
        json=test_interaction
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    data = response.json()
    
    if "interaction_id" in data:
        print(f"\n✅ SUCCESS: interaction_id = {data['interaction_id']}")
    else:
        print(f"\n❌ ERROR: interaction_id not found in response!")
        print(f"Available keys: {list(data.keys())}")
        
except Exception as e:
    print(f"\n❌ Request failed: {e}")
