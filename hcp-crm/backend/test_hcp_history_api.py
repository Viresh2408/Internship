"""
Test the Enhanced HCP History API
==================================
This script demonstrates the new duplicate detection and auto-cleanup functionality.
"""
import requests
import json

API_BASE = "http://localhost:8000"


def test_hcp_history(hcp_name, auto_fix=False):
    """Test the enhanced HCP history endpoint"""
    print(f"\n{'='*100}")
    print(f"📋 TESTING HCP HISTORY API: {hcp_name}")
    print(f"{'='*100}\n")
    
    url = f"{API_BASE}/api/hcp/history/{hcp_name}"
    params = {"auto_fix_duplicates": auto_fix, "limit": 100}
    
    print(f"🔍 Fetching history from: {url}")
    print(f"   Parameters: {params}\n")
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get("success"):
            print(f"❌ {data.get('message', 'No data found')}")
            return
        
        # Display summary
        print(f"✅ SUCCESS!\n")
        print(f"HCP Name: {data['hcp_name']}")
        print(f"Total Interactions: {data['total_interactions']}")
        
        if data.get('duplicates_found', 0) > 0:
            print(f"⚠️  Duplicates Found: {data['duplicates_found']}")
        else:
            print(f"✅ No Duplicates Found")
        
        if data.get('duplicates_removed', 0) > 0:
            print(f"🗑️  Duplicates Removed: {data['duplicates_removed']}")
        
        # Display sentiment summary
        sentiment = data.get('sentiment_summary', {})
        print(f"\n📊 SENTIMENT SUMMARY:")
        print(f"   Positive: {sentiment.get('positive_percentage', 0)}%")
        print(f"   Neutral:  {sentiment.get('neutral_percentage', 0)}%")
        print(f"   Negative: {sentiment.get('negative_percentage', 0)}%")
        print(f"   Trend:    {sentiment.get('trend', 'N/A').title()}")
        
        # Display interactions
        print(f"\n📝 INTERACTION HISTORY:")
        print(f"{'─'*100}\n")
        
        for i, interaction in enumerate(data.get('interactions', []), 1):
            print(f"{i}. Interaction ID: {interaction['id']}")
            print(f"   📅 Date: {interaction['date']} {interaction.get('time') or '(no time)'}")
            print(f"   🏥 Type: {interaction['interaction_type']}")
            print(f"   😊 Sentiment: {interaction['sentiment']}")
            
            if interaction.get('topics_discussed'):
                topics = interaction['topics_discussed'][:120]
                if len(interaction.get('topics_discussed', '')) > 120:
                    topics += "..."
                print(f"   💬 Topics: {topics}")
            
            if interaction.get('ai_summary'):
                summary = interaction['ai_summary'][:150]
                if len(interaction.get('ai_summary', '')) > 150:
                    summary += "..."
                print(f"   📝 AI Summary: {summary}")
            
            if interaction.get('follow_up_actions'):
                print(f"   🎯 Follow-up: {interaction['follow_up_actions']}")
            
            print()
        
        print(f"{'='*100}\n")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_cleanup_all_duplicates(hcp_name=None):
    """Test the cleanup duplicates endpoint"""
    print(f"\n{'='*100}")
    print(f"🧹 TESTING CLEANUP DUPLICATES API")
    print(f"{'='*100}\n")
    
    url = f"{API_BASE}/api/hcp/cleanup-duplicates"
    params = {}
    if hcp_name:
        params['hcp_name'] = hcp_name
        print(f"🔍 Cleaning duplicates for: {hcp_name}")
    else:
        print(f"🔍 Cleaning ALL duplicates in database")
    
    try:
        response = requests.post(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get("success"):
            print(f"\n✅ {data.get('message')}")
            print(f"\nTotal Duplicates Removed: {data.get('total_duplicates_removed', 0)}")
            
            if data.get('cleaned_records'):
                print(f"\nCleaned Records:")
                for record in data['cleaned_records']:
                    print(f"  • {record['hcp_name']} on {record['date']}: Removed {record['removed_count']} duplicate(s)")
        else:
            print(f"❌ {data.get('message', 'Cleanup failed')}")
        
        print(f"\n{'='*100}\n")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    import sys
    
    print("\n" + "="*100)
    print("🧪 HCP-CRM ENHANCED HISTORY API TEST SUITE")
    print("="*100)
    
    # Test 1: Get Dr. Anjali Mehta's history
    test_hcp_history("Dr. Anjali Mehta")
    
    # Test 2: Search and auto-fix any duplicates
    print("\n🔧 Now testing with auto-fix enabled...")
    test_hcp_history("Dr. Anjali Mehta", auto_fix=True)
    
    # Test 3: Global cleanup
    print("\n🧹 Testing global duplicate cleanup...")
    test_cleanup_all_duplicates()
    
    print("\n✅ All tests completed!")
