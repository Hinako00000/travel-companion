#!/usr/bin/env python3
"""
Quick Test for Universal Memory Travel Companion
Quick validation that all systems are working
"""

import sys
import os

# Add path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, '..', 'backend', 'mcp-server'))

def test_basic_functionality():
    """Test basic functionality"""
    print("🚀 Universal Memory Travel Companion - Quick Test")
    print("=" * 55)
    
    success_count = 0
    total_tests = 8
    
    # Test 1: Import modules
    print("\n1. 📦 Testing imports...")
    try:
        from enhanced_tools import (
            list_trips, get_user_context, get_location_context, 
            answer_contextual_question, get_exchange_rates
        )
        print("   ✅ Core modules imported successfully")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Import error: {e}")
    
    # Test 2: Load trips
    print("\n2. 🎯 Testing trip data...")
    try:
        trips = list_trips()
        print(f"   ✅ Found {len(trips)} trips")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Trip loading error: {e}")
    
    # Test 3: User context
    print("\n3. 👤 Testing user context...")
    try:
        user_context = get_user_context()
        user_name = user_context.get('profile', {}).get('name', 'Unknown')
        print(f"   ✅ User context loaded for: {user_name}")
        success_count += 1
    except Exception as e:
        print(f"   ❌ User context error: {e}")
    
    # Test 4: Location context
    print("\n4. 📍 Testing location context...")
    try:
        location_context = get_location_context()
        city = location_context.get('current_location', {}).get('city', 'Unknown')
        print(f"   ✅ Location context loaded for: {city}")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Location context error: {e}")
    
    # Test 5: AI Response (with fallback)
    print("\n5. 🤖 Testing AI response...")
    try:
        result = answer_contextual_question("テスト質問")
        ai_used = "OpenAI GPT" if result.get('ai_used') else "Mock response"
        print(f"   ✅ AI response generated ({ai_used})")
        success_count += 1
    except Exception as e:
        print(f"   ❌ AI response error: {e}")
    
    # Test 6: Exchange rates
    print("\n6. 💱 Testing exchange rates...")
    try:
        rates = get_exchange_rates()
        provider = rates.get('provider', 'unknown')
        print(f"   ✅ Exchange rates loaded from: {provider}")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Exchange rate error: {e}")
    
    # Test 7: Voice tools availability
    print("\n7. 🎤 Testing voice tools...")
    try:
        from voice_tools import VOICE_AVAILABLE, get_available_voices
        if VOICE_AVAILABLE:
            voices = get_available_voices()
            voice_count = len(voices.get('voices', []))
            print(f"   ✅ Voice tools available ({voice_count} voices)")
        else:
            print("   ⚠️  Voice tools available but disabled (missing API key)")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Voice tools error: {e}")
    
    # Test 8: Data directories
    print("\n8. 📁 Testing data directories...")
    try:
        from enhanced_tools import GMAIL_DATA_DIR, LIMITLESS_DATA_DIR, TRIPS_DIR
        dirs_exist = 0
        total_dirs = 3
        
        if os.path.exists(GMAIL_DATA_DIR):
            dirs_exist += 1
        if os.path.exists(LIMITLESS_DATA_DIR):
            dirs_exist += 1 
        if os.path.exists(TRIPS_DIR):
            dirs_exist += 1
            
        print(f"   ✅ Data directories: {dirs_exist}/{total_dirs} available")
        success_count += 1
    except Exception as e:
        print(f"   ❌ Data directory error: {e}")
    
    # Summary
    print(f"\n📊 Test Results: {success_count}/{total_tests} tests passed")
    
    if success_count == total_tests:
        print("🎉 All systems working! Ready for full demo.")
        print("\n🚀 Next steps:")
        print("   1. Run: python interactive_demo.py")
        print("   2. Set OPENAI_API_KEY for full AI features")
        print("   3. Add your Gmail/LimitlessAI data to Universal Memory")
    elif success_count >= 6:
        print("✅ Core systems working. Some features may need setup.")
        print("\n⚙️  Setup needed:")
        
        if not os.getenv('OPENAI_API_KEY'):
            print("   - Set OPENAI_API_KEY environment variable")
        
        print("   - Add Gmail/LimitlessAI data to Universal Memory structure")
        print("\n🚀 Ready to run: python interactive_demo.py")
    else:
        print("⚠️  Some core systems need attention.")
        print("\n🔧 Troubleshooting:")
        print("   1. Check Python environment and packages")
        print("   2. Verify Universal Memory data structure")
        print("   3. Check file paths and permissions")

def show_quick_commands():
    """Show quick command examples"""
    print("\n📋 Quick Command Examples:")
    print("-" * 30)
    print("# Test all features:")
    print("python interactive_demo.py")
    print("\n# Test voice features:")
    print("python voice_demo.py")
    print("\n# Backend test:")
    print("python test_backend_implementation.py")
    print("\n# Live demo:")
    print("python demo_backend.py")
    print("\n# Environment setup:")
    print("export OPENAI_API_KEY='your-key-here'")
    print("pip install openai requests")

if __name__ == "__main__":
    test_basic_functionality()
    show_quick_commands()