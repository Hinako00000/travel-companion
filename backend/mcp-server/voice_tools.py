"""
Voice interaction tools for Universal Memory Travel Companion
Handles speech-to-text and text-to-speech operations
"""

import os
import sys
import tempfile
import base64
from typing import Dict, Any, Optional

# Add path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..', 'src', 'mcp', 'ai'))

try:
    from openai_voice_client import OpenAIVoiceClient, VoiceConversationManager
    VOICE_AVAILABLE = True
except ImportError as e:
    print(f"Voice features disabled: {e}")
    VOICE_AVAILABLE = False
    OpenAIVoiceClient = None
    VoiceConversationManager = None

from enhanced_tools import answer_contextual_question

# Initialize voice client
if VOICE_AVAILABLE:
    try:
        voice_client = OpenAIVoiceClient()
        conversation_manager = VoiceConversationManager(voice_client, None)
        print("✅ OpenAI Voice features initialized")
    except Exception as e:
        print(f"⚠️ Voice features disabled: {e}")
        VOICE_AVAILABLE = False
        voice_client = None
        conversation_manager = None

def process_voice_question(
    audio_base64: str, 
    trip_id: Optional[str] = None,
    voice_preference: str = "alloy"
) -> Dict[str, Any]:
    """Process voice question: audio in → contextual answer → audio out"""
    
    if not VOICE_AVAILABLE:
        return {
            "success": False,
            "error": "音声機能が利用できません。OpenAI API keyを確認してください。"
        }
    
    try:
        # Decode base64 audio data
        audio_data = base64.b64decode(audio_base64)
        
        # Process complete voice interaction
        result = conversation_manager.process_voice_question(
            audio_data=audio_data,
            trip_id=trip_id,
            voice_preference=voice_preference
        )
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"音声処理エラー: {e}"
        }

def speech_to_text(audio_base64: str, language: str = "ja") -> Dict[str, Any]:
    """Convert speech to text using Whisper"""
    
    if not VOICE_AVAILABLE:
        return {
            "success": False,
            "error": "音声認識機能が利用できません"
        }
    
    try:
        # Decode base64 audio
        audio_data = base64.b64decode(audio_base64)
        
        # Use OpenAI Whisper
        result = voice_client.speech_to_text_from_bytes(
            audio_data=audio_data,
            language=language
        )
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"音声認識エラー: {e}",
            "text": ""
        }

def text_to_speech(text: str, voice: str = "alloy") -> Dict[str, Any]:
    """Convert text to speech using OpenAI TTS"""
    
    if not VOICE_AVAILABLE:
        return {
            "success": False,
            "error": "音声合成機能が利用できません"
        }
    
    try:
        # Generate speech
        result = voice_client.text_to_speech(text=text, voice=voice)
        
        if result["success"]:
            # Add base64 encoding for web playback
            result["audio_base64"] = base64.b64encode(result["audio_data"]).decode()
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"音声合成エラー: {e}",
            "audio_data": None
        }

def voice_contextual_answer(
    question_text: str,
    trip_id: Optional[str] = None,
    voice_preference: str = "alloy"
) -> Dict[str, Any]:
    """Get contextual answer and convert to speech"""
    
    try:
        # Get contextual text answer
        context_result = answer_contextual_question(question_text, trip_id)
        
        # Generate appropriate response text
        if context_result.get("context_assembled"):
            # Mock response (in production, use Claude API)
            context = context_result["context_assembled"]
            answer_text = _generate_contextual_response(question_text, context)
        else:
            answer_text = "申し訳ありません。コンテキスト情報の取得に失敗しました。"
        
        # Convert to speech if voice available
        if VOICE_AVAILABLE:
            tts_result = text_to_speech(answer_text, voice_preference)
            
            return {
                "success": True,
                "question": question_text,
                "answer_text": answer_text,
                "audio_available": tts_result["success"],
                "audio_base64": tts_result.get("audio_base64", ""),
                "context_used": context_result.get("context_assembled", {}),
                "voice_error": tts_result.get("error") if not tts_result["success"] else None
            }
        else:
            return {
                "success": True,
                "question": question_text,
                "answer_text": answer_text,
                "audio_available": False,
                "context_used": context_result.get("context_assembled", {}),
                "voice_error": "音声機能が無効です"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": f"コンテキスト回答エラー: {e}",
            "question": question_text
        }

def _generate_contextual_response(question: str, context: Dict) -> str:
    """Generate contextual response based on question and context"""
    
    user_name = context.get("user", {}).get("profile", {}).get("name", "ユーザー")
    location = context.get("location", {}).get("current_location", {}).get("city", "現在地")
    
    # Taxi/price related questions
    if any(word in question for word in ["ぼったくり", "タクシー", "高い", "料金"]):
        taxi_rate = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_taxi_rate", "320円基本料金プラス280メートルごとに80円")
        return f"{location}のタクシー標準料金は{taxi_rate}です。メーターが動いているか確認してみてください。夜間や長距離の場合は割増料金になることがあります。"
    
    # Food related questions  
    elif any(word in question for word in ["お腹", "空いた", "食べ", "レストラン", "飯"]):
        food_prefs = context.get("user", {}).get("profile", {}).get("preferences", {}).get("food", ["地元料理"])
        lunch_price = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_lunch_price", "800円から1200円")
        return f"お疲れ様です！{location}で{food_prefs[0]}がお好みでしたね。ランチの相場は{lunch_price}ぐらいです。近くの美味しいお店をお探ししましょうか？"
    
    # Coffee related questions
    elif any(word in question for word in ["コーヒー", "カフェ", "喫茶"]):
        coffee_price = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_coffee_price", "300円から500円")
        return f"{location}のコーヒーの相場は{coffee_price}です。チェーン店なら300円ぐらい、個人店なら500円ぐらいが一般的ですね。どちらがお好みですか？"
    
    # Budget related questions
    elif any(word in question for word in ["予算", "お金", "支出", "残り"]):
        trip = context.get("trip", {})
        if trip and trip.get("trip_data"):
            budget = trip["trip_data"].get("budget", {}).get("total", 0)
            currency = trip["trip_data"].get("budget", {}).get("currency", "円")
            return f"現在の旅行予算は{budget:,}{currency}ですね。今のところまだ支出は少ないので、予算には余裕があります。何か特別な体験にお金を使いたいものはありますか？"
        else:
            return "予算情報を確認しています。どの旅行の予算についてお知りになりたいですか？"
    
    # Weather/time related
    elif any(word in question for word in ["天気", "暑い", "寒い", "時間"]):
        local_time = context.get("location", {}).get("current_location", {}).get("local_time", "現在時刻")
        weather = context.get("location", {}).get("current_location", {}).get("weather", "曇り、15度")
        return f"現在{location}の時刻は{local_time}、天気は{weather}です。外出には適していそうですね。"
    
    # Generic travel questions
    else:
        return f"{user_name}さん、{location}での「{question}」についてお答えします。現在地の情報を確認して、最適なアドバイスをお伝えしますね。他に何かご質問はありますか？"

def get_available_voices() -> Dict[str, Any]:
    """Get list of available TTS voices"""
    
    return {
        "available": VOICE_AVAILABLE,
        "voices": [
            {"id": "alloy", "name": "Alloy", "description": "中性的で自然な声"},
            {"id": "echo", "name": "Echo", "description": "明るく活発な声"},
            {"id": "fable", "name": "Fable", "description": "温かく親しみやすい声"},
            {"id": "onyx", "name": "Onyx", "description": "深く落ち着いた声"},
            {"id": "nova", "name": "Nova", "description": "若々しく元気な声"},
            {"id": "shimmer", "name": "Shimmer", "description": "穏やかで優しい声"}
        ],
        "recommended": "alloy"
    }

# Voice Tools for MCP
VOICE_TOOLS = [
    {
        "name": "um_voice_question",
        "description": "音声で質問して音声で回答を得る（メイン機能）",
        "input_schema": {
            "type": "object",
            "properties": {
                "audio_base64": {"type": "string", "description": "Base64エンコードされた音声データ"},
                "trip_id": {"type": "string", "description": "オプション：旅行コンテキスト"},
                "voice_preference": {"type": "string", "default": "alloy", "description": "音声の種類"}
            },
            "required": ["audio_base64"]
        },
        "handler": process_voice_question
    },
    {
        "name": "um_speech_to_text",
        "description": "音声をテキストに変換",
        "input_schema": {
            "type": "object", 
            "properties": {
                "audio_base64": {"type": "string", "description": "Base64エンコードされた音声データ"},
                "language": {"type": "string", "default": "ja", "description": "言語コード (ja/en)"}
            },
            "required": ["audio_base64"]
        },
        "handler": speech_to_text
    },
    {
        "name": "um_text_to_speech",
        "description": "テキストを音声に変換",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "音声に変換するテキスト"},
                "voice": {"type": "string", "default": "alloy", "description": "音声の種類"}
            },
            "required": ["text"]
        },
        "handler": text_to_speech
    },
    {
        "name": "um_voice_contextual_answer",
        "description": "テキスト質問に対してコンテキスト回答＋音声生成",
        "input_schema": {
            "type": "object",
            "properties": {
                "question_text": {"type": "string", "description": "質問テキスト"},
                "trip_id": {"type": "string", "description": "オプション：旅行コンテキスト"},
                "voice_preference": {"type": "string", "default": "alloy", "description": "音声の種類"}
            },
            "required": ["question_text"]
        },
        "handler": voice_contextual_answer
    },
    {
        "name": "um_get_available_voices",
        "description": "利用可能な音声の種類を取得",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
        "handler": get_available_voices
    }
]