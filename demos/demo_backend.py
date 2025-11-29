#!/usr/bin/env python3
"""
Demo script for Universal Memory Travel Companion Backend
Shows how the contextual AI and budget features work
"""

import sys
import os

# Add path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, '..', 'backend', 'mcp-server'))

from enhanced_tools import (
    list_trips,
    get_trip_context,
    get_trip_budget,
    answer_contextual_question,
    get_user_context,
    get_location_context
)

def demo_contextual_questions():
    """Demo the main feature: answering questions with full context"""
    
    print("🤖 Universal Memory Travel Companion - Contextual AI Demo")
    print("=" * 60)
    
    # Get available trips
    trips = list_trips()
    trip_id = trips[0]['id'] if trips else None
    
    if trip_id:
        print(f"📍 Current trip context: {trips[0]['title']}")
        print(f"   Destination: {trips[0]['destination']}")
        print(f"   Budget: {trips[0]['budget_total']} {trips[0]['currency']}")
    else:
        print("📍 No active trip - using general context")
    
    print("\n" + "="*60)
    
    # Demo questions
    questions = [
        {
            "japanese": "今ぼったくりタクシーかな？",
            "english": "Am I being overcharged for this taxi?",
            "context": "User asks about taxi prices without providing any context"
        },
        {
            "japanese": "お腹空いた", 
            "english": "I'm hungry",
            "context": "User wants food recommendation based on preferences and location"
        },
        {
            "japanese": "コーヒーが飲みたい",
            "english": "I want coffee",
            "context": "User wants coffee shop recommendation"
        },
        {
            "japanese": "予算大丈夫？",
            "english": "Is my budget okay?", 
            "context": "User asks about budget status without specifying trip"
        }
    ]
    
    for i, q in enumerate(questions, 1):
        print(f"\n🗣️  Question {i}: {q['japanese']}")
        print(f"   ({q['english']})")
        print(f"   Context: {q['context']}")
        
        # Get contextual answer
        result = answer_contextual_question(q['japanese'], trip_id)
        
        if result.get('context_assembled'):
            print("✅ AI has full context:")
            print(f"   - User profile: knows your preferences")
            print(f"   - Location: knows current location and local prices")
            if trip_id:
                print(f"   - Trip: knows current trip budget and details")
            
            # Show what context would be passed to AI
            context = result['context_assembled']
            user = context['user']['profile']
            location = context['location']['current_location']
            
            print(f"\n💡 AI Context Summary:")
            print(f"   User: {user['name']}, likes {user['preferences']['food']}")
            print(f"   Location: {location['city']}, {location['local_time']}")
            print(f"   Local taxi rate: {context['location']['travel_context']['transport']['typical_taxi_rate']}")
            
            if context['trip']:
                trip_info = context['trip']['trip_data']
                print(f"   Trip: {trip_info['title']}")
                print(f"   Budget: {trip_info['budget']['total']} {trip_info['budget']['currency']}")
        
        print(f"\n🤖 AI Response: {result.get('ai_response', 'No response')}")
        print("-" * 60)

def demo_budget_features():
    """Demo budget calculation and transaction tracking"""
    
    print(f"\n💰 Budget Management Demo")
    print("=" * 60)
    
    trips = list_trips()
    
    for trip in trips[:1]:  # Demo first trip
        trip_id = trip['id']
        
        print(f"🎯 Trip: {trip['title']}")
        
        # Get budget details
        budget = get_trip_budget(trip_id)
        
        if not budget.get('error'):
            print(f"   Total Budget: {budget['total_planned']} {budget['currency']}")
            print(f"   Spent: {budget['total_spent']} {budget['currency']}")
            print(f"   Remaining: {budget['total_remaining']} {budget['currency']}")
            print(f"   Progress: {budget['percentage_spent']}% spent")
            
            print(f"\n   📊 Category Breakdown:")
            for category in budget['categories']:
                print(f"      {category['name']}: {category['actual']}/{category['planned']} " +
                      f"({category['percentage_used']}%)")
        else:
            print(f"   ❌ Error: {budget['error']}")

def main():
    """Run the demo"""
    demo_contextual_questions()
    demo_budget_features()
    
    print("\n" + "="*60)
    print("🎉 Demo Complete!")
    print("\nKey Features Demonstrated:")
    print("✅ Contextual AI - answers questions without requiring context")
    print("✅ User Profile - knows preferences and travel history")
    print("✅ Location Awareness - local prices, culture, safety info")
    print("✅ Trip Context - current trip details and budget status")
    print("✅ Budget Tracking - real-time spending vs planned budget")
    print("\nTo enable AI features:")
    print("export ANTHROPIC_API_KEY=your-key-here")
    print("pip install anthropic")

if __name__ == "__main__":
    main()