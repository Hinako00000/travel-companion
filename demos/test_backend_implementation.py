#!/usr/bin/env python3
"""
Test script for Universal Memory Travel Companion backend implementation
Tests MCP tools, data loading, and AI integration
"""

import sys
import os
import json

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'src'))

# Import from the correct location
sys.path.insert(0, os.path.join(current_dir, '..', 'backend', 'mcp-server'))

from enhanced_tools import (
    list_trips,
    get_trip_context, 
    get_trip_budget,
    get_user_context,
    get_location_context,
    answer_contextual_question
)

def test_data_loading():
    """Test basic data loading functionality"""
    print("🔍 Testing data loading...")
    
    # Test trip listing
    trips = list_trips()
    print(f"✅ Found {len(trips)} trips")
    for trip in trips:
        print(f"   - {trip.get('id')}: {trip.get('title', trip.get('destination'))}")
    
    if trips:
        # Test trip context loading
        trip_id = trips[0]['id']
        print(f"\n🔍 Testing trip context for {trip_id}...")
        context = get_trip_context(trip_id)
        
        if not context.get('error'):
            print(f"✅ Trip context loaded successfully")
            print(f"   - Destination: {context.get('destination', {}).get('city')}")
            print(f"   - Status: {context.get('status')}")
            print(f"   - Travelers: {len(context.get('travelers', []))}")
        else:
            print(f"❌ Error loading trip context: {context.get('error')}")
        
        # Test budget calculation
        print(f"\n🔍 Testing budget calculation for {trip_id}...")
        budget = get_trip_budget(trip_id)
        
        if not budget.get('error'):
            print(f"✅ Budget calculated successfully")
            print(f"   - Total planned: {budget.get('total_planned')} {budget.get('currency')}")
            print(f"   - Total spent: {budget.get('total_spent')} {budget.get('currency')}")
            print(f"   - Remaining: {budget.get('total_remaining')} {budget.get('currency')}")
            print(f"   - Categories: {len(budget.get('categories', []))}")
        else:
            print(f"❌ Error calculating budget: {budget.get('error')}")
    
    print()

def test_context_functions():
    """Test user and location context functions"""
    print("🔍 Testing context functions...")
    
    # Test user context
    user_ctx = get_user_context()
    print(f"✅ User context loaded")
    print(f"   - Name: {user_ctx.get('profile', {}).get('name')}")
    print(f"   - Food preferences: {user_ctx.get('profile', {}).get('preferences', {}).get('food')}")
    
    # Test location context
    location_ctx = get_location_context()
    print(f"✅ Location context loaded")
    print(f"   - Current city: {location_ctx.get('current_location', {}).get('city')}")
    print(f"   - Typical taxi rate: {location_ctx.get('travel_context', {}).get('transport', {}).get('typical_taxi_rate')}")
    
    print()

def test_contextual_questions():
    """Test contextual question answering"""
    print("🔍 Testing contextual question answering...")
    
    # Test questions
    questions = [
        "今ぼったくりタクシーかな？", 
        "お腹空いた",
        "コーヒーが飲みたい",
        "予算大丈夫？"
    ]
    
    trips = list_trips()
    trip_id = trips[0]['id'] if trips else None
    
    for question in questions:
        print(f"\n❓ Question: {question}")
        
        result = answer_contextual_question(question, trip_id)
        
        if result.get('context_assembled'):
            print("✅ Context assembled successfully")
            print("   - User context: ✓")
            print("   - Location context: ✓")
            if trip_id:
                print("   - Trip context: ✓")
            print("   [In production, this would be sent to Claude AI]")
        else:
            print(f"❌ Context assembly failed: {result}")

def test_ai_features():
    """Test AI integration features if available"""
    print("🔍 Testing AI features...")
    
    try:
        from ai_tools import (
            extract_transactions_from_text,
            smart_answer_question,
            AI_AVAILABLE
        )
        
        if not AI_AVAILABLE:
            print("⚠️  AI features disabled (missing API key or anthropic package)")
            return
        
        print("✅ AI features available")
        
        # Test transaction extraction from text
        sample_text = "I spent ¥1,500 at Starbucks for coffee this morning"
        print(f"\n🔍 Testing transaction extraction from text...")
        print(f"   Sample: {sample_text}")
        
        result = extract_transactions_from_text(sample_text, "test")
        
        if result.get('success'):
            print(f"✅ Extracted {result.get('transactions_extracted')} transactions")
            for tx in result.get('transactions', []):
                print(f"   - {tx.get('merchant')}: {tx.get('amount')} {tx.get('currency')}")
        else:
            print(f"❌ Extraction failed: {result.get('error')}")
        
        # Test smart question answering
        print(f"\n🔍 Testing smart question answering...")
        question = "Is ¥1500 expensive for coffee in Tokyo?"
        
        answer_result = smart_answer_question(question)
        
        if answer_result.get('answer'):
            print(f"✅ AI answer received")
            print(f"   Question: {question}")
            print(f"   Answer: {answer_result.get('answer')[:100]}...")
        else:
            print(f"❌ AI answer failed: {answer_result.get('error')}")
            
    except ImportError as e:
        print(f"⚠️  AI features not available: {e}")

def test_transaction_file():
    """Test transaction file structure"""
    print("🔍 Testing transaction file structure...")
    
    # Use environment variable or relative path
    base_dir = os.getenv('UM_DATA_ROOT', os.path.join(os.path.dirname(__file__), '../../../data/memory'))
    transaction_file = os.path.join(base_dir, "structured/finance/transactions/tx_limitless_c7b826d4.yaml")
    
    if os.path.exists(transaction_file):
        print(f"✅ Transaction file exists: {os.path.basename(transaction_file)}")
        
        import yaml
        with open(transaction_file, 'r') as f:
            tx_data = yaml.safe_load(f)
        
        print(f"   - Transaction ID: {tx_data.get('transaction_id')}")
        print(f"   - Amount: {tx_data.get('amount')} {tx_data.get('currency')}")
        print(f"   - Category: {tx_data.get('category')}")
        print(f"   - Status: {tx_data.get('status')}")
    else:
        print(f"❌ Transaction file not found")
    
    print()

def main():
    """Run all tests"""
    print("🚀 Universal Memory Travel Companion Backend Tests")
    print("=" * 60)
    
    test_transaction_file()
    test_data_loading()
    test_context_functions()
    test_contextual_questions()
    test_ai_features()
    
    print("=" * 60)
    print("✅ Backend implementation testing complete!")
    print()
    print("Next steps:")
    print("1. Set ANTHROPIC_API_KEY environment variable for AI features")
    print("2. Test with: python test_backend_implementation.py")
    print("3. Start MCP server: cd src/mcp && python server.py")
    print("4. Test MCP tools via API calls")

if __name__ == "__main__":
    main()