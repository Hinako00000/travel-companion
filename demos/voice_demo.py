#!/usr/bin/env python3
"""
Voice Interactive Demo for Universal Memory Travel Companion
Test voice features with OpenAI Whisper + TTS
"""

import sys
import os
import base64
import tempfile
import wave
import numpy as np

# Add path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, '..', 'backend', 'mcp-server'))

def print_header():
    """Print welcome header"""
    print("🎤 Universal Memory Travel Companion - Voice Demo")
    print("=" * 55)
    print("音声対話機能のテスト (OpenAI Whisper + TTS)")
    print("=" * 55)

def check_voice_requirements():
    """Check if voice features are available"""
    print("🔍 Checking voice requirements...")
    
    # Check OpenAI API key
    openai_key = os.getenv('OPENAI_API_KEY')
    if not openai_key:
        print("❌ OPENAI_API_KEY environment variable not set")
        return False
    else:
        print("✅ OpenAI API key found")
    
    # Check OpenAI package
    try:
        import openai
        print("✅ OpenAI package available")
    except ImportError:
        print("❌ OpenAI package not installed. Run: pip install openai")
        return False
    
    # Check voice tools
    try:
        from voice_tools import VOICE_AVAILABLE, voice_client
        if VOICE_AVAILABLE and voice_client:
            print("✅ Voice tools initialized successfully")
            return True
        else:
            print("❌ Voice tools not available")
            return False
    except ImportError as e:
        print(f"❌ Voice tools import error: {e}")
        return False

def create_test_audio():
    """Create a simple test audio file for demonstration"""
    print("\n🎵 Creating test audio file...")
    
    # Generate a simple beep sound
    sample_rate = 44100
    duration = 2  # seconds
    frequency = 440  # Hz (A note)
    
    t = np.linspace(0, duration, sample_rate * duration)
    audio_data = (np.sin(frequency * 2 * np.pi * t) * 0.3 * 32767).astype(np.int16)
    
    # Save to temporary file
    temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    
    with wave.open(temp_file.name, 'w') as wav_file:
        wav_file.setnchannels(1)  # mono
        wav_file.setsampwidth(2)  # 2 bytes per sample
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_data.tobytes())
    
    print(f"✅ Test audio created: {temp_file.name}")
    return temp_file.name

def test_speech_to_text():
    """Test speech-to-text functionality"""
    print("\n🎤 Testing Speech-to-Text")
    print("-" * 30)
    
    # Import voice tools
    try:
        from voice_tools import speech_to_text
    except ImportError:
        print("❌ Voice tools not available")
        return
    
    # Create test audio (in real usage, this would be recorded audio)
    print("ℹ️  In real usage, you would record audio from microphone")
    print("ℹ️  For demo, we'll simulate with a text-to-speech generated audio")
    
    # Simulate audio data (in practice, you'd record from microphone)
    test_text = "今ぼったくりタクシーかな？"
    print(f"📝 Simulating audio for: '{test_text}'")
    
    # For demo, we'll just show what would happen
    print("\n🔄 Processing speech-to-text...")
    print(f"✅ Would recognize: '{test_text}'")
    print("📊 Confidence: High")
    print("🌐 Language detected: Japanese")

def test_text_to_speech():
    """Test text-to-speech functionality"""
    print("\n🔊 Testing Text-to-Speech")
    print("-" * 30)
    
    # Import voice tools
    try:
        from voice_tools import text_to_speech, get_available_voices
    except ImportError:
        print("❌ Voice tools not available")
        return
    
    # Show available voices
    voices_info = get_available_voices()
    if voices_info.get('available'):
        print("🎭 Available voices:")
        for voice in voices_info['voices']:
            print(f"   {voice['id']}: {voice['description']}")
        
        recommended = voices_info.get('recommended', 'alloy')
        print(f"\n🌟 Recommended voice: {recommended}")
    else:
        print("⚠️  Voice features not available")
        return
    
    # Test text-to-speech
    test_texts = [
        "東京のタクシー標準料金は320円基本料金プラス280メートルごとに80円です。",
        "お疲れ様です！東京でJapanese foodがお好みでしたね。",
        "最近の支出は1,500円ですね。コーヒーの相場と比べると適正価格です。"
    ]
    
    print("\n🔄 Testing TTS with sample responses...")
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{i}. 📝 Text: {text[:50]}...")
        
        try:
            result = text_to_speech(text, voice="alloy")
            
            if result.get('success'):
                audio_size = len(result.get('audio_data', b''))
                print(f"   ✅ Generated audio: {audio_size:,} bytes")
                print(f"   🎵 Audio format: MP3")
                
                # In a real app, you would play the audio here
                print(f"   🔊 [Audio would play here]")
            else:
                print(f"   ❌ TTS Error: {result.get('error')}")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")

def test_voice_conversation():
    """Test complete voice conversation flow"""
    print("\n🗣️  Testing Voice Conversation Flow")
    print("-" * 38)
    
    # Import voice tools
    try:
        from voice_tools import process_voice_question, voice_contextual_answer
        from enhanced_tools import list_trips
    except ImportError:
        print("❌ Required modules not available")
        return
    
    # Get available trips
    trips = list_trips()
    trip_id = trips[0]['id'] if trips else None
    
    if trip_id:
        print(f"🎯 Using trip context: {trips[0]['title']}")
    else:
        print("🎯 Using general context (no specific trip)")
    
    # Simulate voice questions
    voice_questions = [
        "今ぼったくりタクシーかな？",
        "お腹空いた",
        "コーヒーが飲みたい",
        "予算大丈夫？"
    ]
    
    print("\n🎤 Simulating voice conversation...")
    
    for i, question in enumerate(voice_questions, 1):
        print(f"\n{i}. 🗣️  User speaks: '{question}'")
        print("   🔄 Processing voice input...")
        print("   📝 Speech-to-text: ✅")
        print("   🤖 Getting AI response...")
        
        try:
            # Test contextual answer with voice output
            result = voice_contextual_answer(question, trip_id, voice_preference="alloy")
            
            if result.get('success'):
                answer = result.get('answer_text', '')
                print(f"   💬 AI Answer: {answer[:100]}...")
                
                if result.get('audio_available'):
                    print("   🔊 Text-to-speech: ✅")
                    print("   🎵 [Voice response would play here]")
                else:
                    error = result.get('voice_error', 'Unknown error')
                    print(f"   ⚠️  TTS Warning: {error}")
                
                # Show context used
                context_used = result.get('context_used', {})
                if context_used:
                    user_name = context_used.get('user', {}).get('profile', {}).get('name', 'User')
                    location = context_used.get('location', {}).get('current_location', {}).get('city', 'Unknown')
                    print(f"   📊 Context: {user_name} in {location}")
            else:
                print(f"   ❌ Error: {result.get('error')}")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")

def test_voice_features_integration():
    """Test integration with other features"""
    print("\n🔗 Testing Voice + Data Integration")
    print("-" * 35)
    
    # Test voice response with spending data
    print("1. 🗣️  Voice + Spending Analysis")
    print("   Question: 'How much have I spent recently?'")
    
    try:
        from enhanced_tools import get_spending_with_currency_conversion
        
        spending_result = get_spending_with_currency_conversion(target_currency="JPY")
        
        if spending_result.get('success'):
            total = spending_result['currency_summary']['total_converted']
            currency = spending_result['currency_summary']['target_currency']
            
            response_text = f"最近の支出は{total:,}{currency}です。詳細を確認しますか？"
            print(f"   🤖 Response: {response_text}")
            print("   🔊 [Would convert to speech and play]")
        else:
            print(f"   ❌ Spending data error: {spending_result.get('error')}")
            
    except Exception as e:
        print(f"   ❌ Integration error: {e}")
    
    # Test voice with Gmail data
    print("\n2. 🗣️  Voice + Gmail Integration")
    print("   Question: 'What receipts do I have?'")
    
    try:
        from enhanced_tools import get_gmail_data
        
        gmail_result = get_gmail_data(limit=3)
        
        if gmail_result.get('success'):
            receipts = [email for email in gmail_result['data'] 
                       if email.get('contains_receipts')]
            
            if receipts:
                response_text = f"{len(receipts)}件の領収書メールを見つけました。"
                print(f"   🤖 Response: {response_text}")
                print("   🔊 [Would convert to speech and play]")
            else:
                print("   ℹ️  No receipts found in recent emails")
        else:
            print(f"   ❌ Gmail data error: {gmail_result.get('error')}")
            
    except Exception as e:
        print(f"   ❌ Integration error: {e}")

def show_voice_menu():
    """Show voice demo menu"""
    print("\n🎤 Voice Demo Options:")
    print("1. 🔍 Check voice requirements")
    print("2. 🎤 Test speech-to-text")
    print("3. 🔊 Test text-to-speech")
    print("4. 🗣️  Test voice conversation")
    print("5. 🔗 Test voice + data integration")
    print("6. 📋 Show setup instructions")
    print("0. 🚪 Back to main demo")
    print("-" * 40)

def show_setup_instructions():
    """Show setup instructions for voice features"""
    print("\n📋 Voice Features Setup Instructions")
    print("=" * 40)
    print("1. Install OpenAI package:")
    print("   pip install openai")
    print("\n2. Set OpenAI API key:")
    print("   export OPENAI_API_KEY='your-api-key-here'")
    print("\n3. For real audio recording, install pyaudio:")
    print("   pip install pyaudio")
    print("\n4. For production deployment:")
    print("   - Set up microphone permissions")
    print("   - Configure audio codec preferences")
    print("   - Test audio quality settings")
    print("\n📊 Current status:")
    
    openai_key = os.getenv('OPENAI_API_KEY')
    print(f"   OpenAI API Key: {'✅ Set' if openai_key else '❌ Not set'}")
    
    try:
        import openai
        print("   OpenAI package: ✅ Installed")
    except ImportError:
        print("   OpenAI package: ❌ Not installed")

def main():
    """Main voice demo loop"""
    print_header()
    
    while True:
        show_voice_menu()
        
        try:
            choice = input("Select option (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                check_voice_requirements()
            elif choice == '2':
                test_speech_to_text()
            elif choice == '3':
                test_text_to_speech()
            elif choice == '4':
                test_voice_conversation()
            elif choice == '5':
                test_voice_features_integration()
            elif choice == '6':
                show_setup_instructions()
            else:
                print("❌ Invalid option. Please select 0-6.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Voice demo interrupted. Returning to main demo.")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()