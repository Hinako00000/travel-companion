#!/usr/bin/env python3
"""
Interactive Demo for Universal Memory Travel Companion
Allows user to test all features interactively including AI responses
"""

import sys
import os
import json

# Add path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, '..', 'backend', 'mcp-server'))

from enhanced_tools import (
    list_trips,
    get_trip_context,
    get_trip_budget,
    answer_contextual_question,
    get_user_context,
    get_location_context,
    get_gmail_data,
    get_limitless_data,
    extract_travel_events,
    get_exchange_rates,
    convert_currency,
    get_spending_with_currency_conversion
)

def print_header():
    """Print welcome header"""
    print("🤖 Universal Memory Travel Companion - Interactive Demo")
    print("=" * 70)
    print("音声対話、Gmail・LimitlessAI統合、為替レート機能をテスト")
    print("=" * 70)

def show_menu():
    """Show main menu options"""
    print("\n📋 Available Features:")
    print("1. 💬 Ask contextual question (メイン機能)")
    print("2. 📊 View trip context and budget")
    print("3. 📧 Check Gmail data and spending")
    print("4. 🗣️  Check LimitlessAI conversations")
    print("5. 🌍 Get travel events summary")
    print("6. 💱 Check exchange rates")
    print("7. 💴 Convert currency")
    print("8. 📈 Get spending summary with conversion")
    print("9. 🎤 Voice interaction demo (音声対話)")
    print("10. 🔧 Show system status")
    print("0. 🚪 Exit")
    print("-" * 50)

def test_contextual_questions():
    """Interactive contextual question testing"""
    print("\n💬 Contextual AI Testing")
    print("-" * 30)
    
    # Show available trips
    trips = list_trips()
    if trips:
        print(f"🎯 Available trips:")
        for i, trip in enumerate(trips, 1):
            print(f"  {i}. {trip['title']} ({trip['destination']})")
        
        # Ask user to select trip
        try:
            trip_choice = input("\nSelect trip number (or press Enter for no trip): ").strip()
            trip_id = None
            if trip_choice.isdigit():
                trip_idx = int(trip_choice) - 1
                if 0 <= trip_idx < len(trips):
                    trip_id = trips[trip_idx]['id']
                    print(f"✅ Selected trip: {trips[trip_idx]['title']}")
        except (ValueError, IndexError):
            trip_id = None
    else:
        print("⚠️  No trips found")
        trip_id = None
    
    print("\n🤖 Ask any travel question (in Japanese or English):")
    print("例: 今ぼったくりタクシーかな？/ お腹空いた / コーヒー飲みたい")
    
    while True:
        question = input("\n❓ Your question (or 'back' to return): ").strip()
        
        if question.lower() in ['back', 'b', '戻る']:
            break
        
        if not question:
            continue
        
        print(f"\n🔄 Processing question: '{question}'...")
        
        # Get AI response
        result = answer_contextual_question(question, trip_id)
        
        print(f"\n🤖 AI Response:")
        print("-" * 40)
        print(result.get('ai_response', 'No response available'))
        
        # Show context used
        if result.get('context_assembled'):
            ai_used = "✅ OpenAI GPT" if result.get('ai_used') else "⚠️  Mock Response"
            print(f"\n📊 Context used: {ai_used}")
            
            context = result['context_assembled']
            user_name = context.get('user', {}).get('profile', {}).get('name', 'Unknown')
            location = context.get('location', {}).get('current_location', {}).get('city', 'Unknown')
            print(f"   User: {user_name} in {location}")
            
            spending = context.get('spending_summary', {})
            if spending.get('total_spending', 0) > 0:
                print(f"   Recent spending: {spending['total_spending']:,} {spending.get('currency', 'JPY')}")
        
        print("-" * 40)

def test_trip_info():
    """Show trip context and budget information"""
    print("\n📊 Trip Information")
    print("-" * 25)
    
    trips = list_trips()
    if not trips:
        print("⚠️  No trips found")
        return
    
    for i, trip in enumerate(trips, 1):
        print(f"\n{i}. 🎯 Trip: {trip['title']}")
        print(f"   📍 Destination: {trip['destination']}")
        print(f"   💰 Budget: {trip['budget_total']:,} {trip['currency']}")
        print(f"   📅 Status: {trip['status']}")
        
        # Get detailed budget
        budget = get_trip_budget(trip['id'])
        if not budget.get('error'):
            print(f"   💸 Spent: {budget['total_spent']:,} {budget['currency']}")
            print(f"   💵 Remaining: {budget['total_remaining']:,} {budget['currency']}")
            print(f"   📈 Progress: {budget['percentage_spent']}% spent")

def test_gmail_data():
    """Test Gmail data extraction"""
    print("\n📧 Gmail Data Analysis")
    print("-" * 25)
    
    # Get recent Gmail data
    gmail_result = get_gmail_data(limit=5, date_range="7d")
    
    if gmail_result.get('success'):
        gmail_data = gmail_result.get('data', [])
        print(f"📊 Found {len(gmail_data)} Gmail files (last 7 days)")
        
        total_spending = 0
        spending_count = 0
        
        for email in gmail_data:
            print(f"\n📧 {email['filename']}")
            print(f"   📅 Date: {email['date'][:10]}")
            
            spending = email.get('spending_detected', {})
            if spending.get('detected'):
                print(f"   💰 Amount: {spending['amount']} {spending['currency']}")
                if spending.get('merchant'):
                    print(f"   🏪 Merchant: {spending['merchant']}")
                
                # Add to total (convert to JPY if needed)
                if spending.get('conversion_to_jpy'):
                    conversion = spending['conversion_to_jpy']
                    converted = conversion['converted_amount']
                    rate = conversion['exchange_rate']
                    print(f"   🔄 JPY: {converted:,} (rate: {rate:.4f})")
                    total_spending += converted
                elif spending['currency'] == 'JPY':
                    total_spending += spending['amount']
                
                spending_count += 1
            else:
                print(f"   ℹ️  No spending detected")
        
        if spending_count > 0:
            print(f"\n💸 Total Gmail spending: {total_spending:,} JPY ({spending_count} transactions)")
    else:
        print(f"❌ Error: {gmail_result.get('error')}")

def test_limitless_data():
    """Test LimitlessAI data extraction"""
    print("\n🗣️  LimitlessAI Conversation Analysis")
    print("-" * 35)
    
    limitless_result = get_limitless_data(limit=5, date_range="7d")
    
    if limitless_result.get('success'):
        limitless_data = limitless_result.get('data', [])
        print(f"📊 Found {len(limitless_data)} conversation files (last 7 days)")
        
        for conv in limitless_data:
            print(f"\n🗣️  {conv['filename']}")
            print(f"   📅 Date: {conv['date'][:10]}")
            
            spending = conv.get('spending_detected', {})
            if spending.get('detected'):
                print(f"   💰 Spending: {spending['amount']} {spending['currency']}")
                if spending.get('context'):
                    print(f"   📝 Context: {spending['context']}")
            
            personal_ctx = conv.get('personal_context', {})
            if personal_ctx.get('food_mentions'):
                print(f"   🍽️  Food: {', '.join(personal_ctx['food_mentions'][:3])}")
            if personal_ctx.get('activity_mentions'):
                print(f"   🎯 Activities: {', '.join(personal_ctx['activity_mentions'][:3])}")
    else:
        print(f"❌ Error: {limitless_result.get('error')}")

def test_travel_events():
    """Test travel events extraction"""
    print("\n🌍 Travel Events Summary")
    print("-" * 25)
    
    events_result = extract_travel_events()
    
    if events_result.get('success'):
        events = events_result.get('events', [])
        spending_summary = events_result.get('spending_summary', {})
        
        print(f"📊 Found {len(events)} travel-related events")
        
        # Show spending summary
        if spending_summary.get('total_spending', 0) > 0:
            print(f"\n💰 Total Spending: {spending_summary['total_spending']:,} {spending_summary['currency']}")
            breakdown = spending_summary.get('breakdown_by_source', {})
            for source, amount in breakdown.items():
                if amount > 0:
                    print(f"   {source}: {amount:,} {spending_summary['currency']}")
        
        # Show recent events
        print(f"\n📅 Recent Events:")
        for event in events[:3]:
            print(f"\n🎯 {event['event_type'].title()}")
            print(f"   📁 Source: {event['source']} - {event['source_file']}")
            print(f"   📅 Date: {event['date'][:10]}")
            
            spending = event.get('spending_detected', {})
            if spending.get('detected'):
                print(f"   💰 Amount: {spending['amount']} {spending['currency']}")
    else:
        print(f"❌ Error: {events_result.get('error')}")

def test_exchange_rates():
    """Test exchange rate functionality"""
    print("\n💱 Exchange Rates")
    print("-" * 18)
    
    rates_result = get_exchange_rates("JPY")
    
    if rates_result.get('success'):
        rates = rates_result.get('rates', {})
        print(f"📊 Exchange rates (base: JPY)")
        print(f"📅 Updated: {rates_result.get('last_updated')}")
        print(f"🔗 Provider: {rates_result.get('provider')}")
        
        # Show major currencies
        major_currencies = ['USD', 'EUR', 'GBP', 'CNY', 'KRW']
        for currency in major_currencies:
            if currency in rates:
                rate = rates[currency]
                print(f"   1 JPY = {rate:.6f} {currency}")
    else:
        print(f"⚠️  Using fallback rates: {rates_result.get('error')}")
        fallback = rates_result.get('fallback_rates', {})
        for currency, rate in fallback.items():
            print(f"   1 JPY ≈ {rate:.6f} {currency}")

def test_currency_conversion():
    """Interactive currency conversion"""
    print("\n💴 Currency Conversion")
    print("-" * 22)
    
    while True:
        amount_str = input("Amount to convert (or 'back'): ").strip()
        if amount_str.lower() in ['back', 'b', '戻る']:
            break
        
        try:
            amount = float(amount_str)
        except ValueError:
            print("❌ Please enter a valid number")
            continue
        
        from_currency = input("From currency (USD, EUR, JPY, etc.): ").strip().upper()
        to_currency = input("To currency (default: JPY): ").strip().upper() or "JPY"
        
        print(f"\n🔄 Converting {amount} {from_currency} to {to_currency}...")
        
        result = convert_currency(amount, from_currency, to_currency)
        
        if result.get('success'):
            print(f"✅ Result: {result['converted_amount']:,} {result['converted_currency']}")
            print(f"📊 Exchange rate: 1 {from_currency} = {result['exchange_rate']:.6f} {to_currency}")
            print(f"📅 Rate date: {result['rate_date']}")
            if result.get('warning'):
                print(f"⚠️  {result['warning']}")
        else:
            print(f"❌ Error: {result.get('error')}")

def test_spending_conversion():
    """Test spending summary with currency conversion"""
    print("\n📈 Spending Summary with Currency Conversion")
    print("-" * 42)
    
    target_currency = input("Target currency for conversion (default: JPY): ").strip().upper() or "JPY"
    
    result = get_spending_with_currency_conversion(target_currency=target_currency)
    
    if result.get('success'):
        currency_summary = result.get('currency_summary', {})
        
        print(f"💰 Total spending: {currency_summary['total_converted']:,} {currency_summary['target_currency']}")
        
        breakdown = currency_summary.get('breakdown_by_original_currency', {})
        if breakdown:
            print(f"\n📊 Breakdown by original currency:")
            for currency, info in breakdown.items():
                print(f"   {currency}: {info['original_total']:,} → {info['converted_total']:,} {target_currency}")
                print(f"        (Rate: {info['exchange_rate']:.6f}, Transactions: {info['count']})")
        
        rates_info = currency_summary.get('exchange_rates_used', {})
        print(f"\n📅 Exchange rates from: {rates_info.get('provider')} ({rates_info.get('last_updated')})")
    else:
        print(f"❌ Error: {result.get('error')}")

def run_voice_demo():
    """Launch voice interaction demo"""
    print("\n🎤 Launching Voice Demo...")
    print("-" * 25)
    
    try:
        # Import and run voice demo
        voice_demo_path = os.path.join(current_dir, 'voice_demo.py')
        
        if os.path.exists(voice_demo_path):
            print("🚀 Starting voice demo...")
            exec(open(voice_demo_path).read())
        else:
            print("❌ Voice demo file not found")
            
    except Exception as e:
        print(f"❌ Error launching voice demo: {e}")

def show_system_status():
    """Show system status and configuration"""
    print("\n🔧 System Status")
    print("-" * 16)
    
    # Check API keys
    openai_key = os.getenv('OPENAI_API_KEY')
    print(f"🔑 OpenAI API Key: {'✅ Set' if openai_key else '❌ Not set'}")
    
    # Check data directories
    from enhanced_tools import GMAIL_DATA_DIR, LIMITLESS_DATA_DIR, TRIPS_DIR, TRANSACTIONS_DIR
    
    print(f"\n📁 Data Directories:")
    print(f"   Gmail: {'✅' if os.path.exists(GMAIL_DATA_DIR) else '❌'} {GMAIL_DATA_DIR}")
    print(f"   LimitlessAI: {'✅' if os.path.exists(LIMITLESS_DATA_DIR) else '❌'} {LIMITLESS_DATA_DIR}")
    print(f"   Trips: {'✅' if os.path.exists(TRIPS_DIR) else '❌'} {TRIPS_DIR}")
    print(f"   Transactions: {'✅' if os.path.exists(TRANSACTIONS_DIR) else '❌'} {TRANSACTIONS_DIR}")
    
    # Check available trips
    trips = list_trips()
    print(f"\n🎯 Available Trips: {len(trips)}")
    
    # Test AI availability
    try:
        test_result = answer_contextual_question("test", None)
        ai_status = "✅ Working" if test_result.get('ai_used') else "⚠️  Fallback mode"
        provider = test_result.get('ai_provider', 'unknown')
        print(f"🤖 AI Service: {ai_status} ({provider})")
    except Exception as e:
        print(f"🤖 AI Service: ❌ Error - {e}")

def main():
    """Main interactive loop"""
    print_header()
    
    while True:
        show_menu()
        
        try:
            choice = input("Select option (0-9): ").strip()
            
            if choice == '0':
                print("\n👋 Goodbye! Thank you for testing Universal Memory Travel Companion!")
                break
            elif choice == '1':
                test_contextual_questions()
            elif choice == '2':
                test_trip_info()
            elif choice == '3':
                test_gmail_data()
            elif choice == '4':
                test_limitless_data()
            elif choice == '5':
                test_travel_events()
            elif choice == '6':
                test_exchange_rates()
            elif choice == '7':
                test_currency_conversion()
            elif choice == '8':
                test_spending_conversion()
            elif choice == '9':
                run_voice_demo()
            elif choice == '10':
                show_system_status()
            else:
                print("❌ Invalid option. Please select 0-10.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()