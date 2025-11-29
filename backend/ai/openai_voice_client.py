"""
OpenAI Voice Integration for Universal Memory Travel Companion
Handles speech-to-text (Whisper) and text-to-speech (TTS) for voice interactions
"""

import os
import io
import base64
from typing import Dict, Any, Optional
from datetime import datetime

try:
    from openai import OpenAI
except ImportError:
    print("Warning: openai package not installed. Install with: pip install openai")
    OpenAI = None

class OpenAIVoiceClient:
    """OpenAI voice client for speech recognition and synthesis"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable required")
        
        if OpenAI is None:
            raise ImportError("openai package required. Install with: pip install openai")
            
        self.client = OpenAI(api_key=self.api_key)
        
    def speech_to_text(self, audio_file_path: str, language: str = "ja") -> Dict[str, Any]:
        """Convert speech to text using Whisper API"""
        
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language,  # "ja" for Japanese, "en" for English
                    response_format="verbose_json",
                    timestamp_granularities=["word"]
                )
            
            return {
                "success": True,
                "text": transcript.text,
                "language": transcript.language,
                "duration": transcript.duration,
                "words": transcript.words if hasattr(transcript, 'words') else [],
                "metadata": {
                    "model": "whisper-1",
                    "timestamp": datetime.now().isoformat(),
                    "file_path": audio_file_path
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Speech recognition failed: {e}",
                "text": "",
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "file_path": audio_file_path
                }
            }

    def speech_to_text_from_bytes(self, audio_data: bytes, filename: str = "audio.wav", language: str = "ja") -> Dict[str, Any]:
        """Convert speech to text from audio bytes"""
        
        try:
            # Create a file-like object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = filename  # Required for OpenAI API
            
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language,
                response_format="verbose_json"
            )
            
            return {
                "success": True,
                "text": transcript.text,
                "language": transcript.language,
                "duration": transcript.duration,
                "metadata": {
                    "model": "whisper-1",
                    "timestamp": datetime.now().isoformat(),
                    "audio_size_bytes": len(audio_data)
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Speech recognition failed: {e}",
                "text": "",
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "audio_size_bytes": len(audio_data)
                }
            }

    def text_to_speech(self, text: str, voice: str = "alloy", output_path: Optional[str] = None) -> Dict[str, Any]:
        """Convert text to speech using OpenAI TTS API"""
        
        try:
            # Available voices: alloy, echo, fable, onyx, nova, shimmer
            response = self.client.audio.speech.create(
                model="tts-1",  # or "tts-1-hd" for higher quality
                voice=voice,
                input=text,
                response_format="mp3"
            )
            
            # Save to file if path provided
            if output_path:
                with open(output_path, "wb") as f:
                    f.write(response.content)
                
                return {
                    "success": True,
                    "output_path": output_path,
                    "audio_data": response.content,
                    "text": text,
                    "metadata": {
                        "model": "tts-1",
                        "voice": voice,
                        "timestamp": datetime.now().isoformat(),
                        "audio_size_bytes": len(response.content)
                    }
                }
            else:
                return {
                    "success": True,
                    "audio_data": response.content,
                    "text": text,
                    "metadata": {
                        "model": "tts-1",
                        "voice": voice,
                        "timestamp": datetime.now().isoformat(),
                        "audio_size_bytes": len(response.content)
                    }
                }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Text-to-speech failed: {e}",
                "audio_data": None,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "text": text
                }
            }

    def get_audio_base64(self, text: str, voice: str = "alloy") -> str:
        """Get audio as base64 string for web playback"""
        
        result = self.text_to_speech(text, voice)
        
        if result["success"]:
            return base64.b64encode(result["audio_data"]).decode()
        else:
            return ""

    def detect_language(self, audio_file_path: str) -> Dict[str, Any]:
        """Detect language from audio file"""
        
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    response_format="verbose_json"
                )
            
            return {
                "success": True,
                "detected_language": transcript.language,
                "text_sample": transcript.text[:100] + "..." if len(transcript.text) > 100 else transcript.text,
                "confidence": "high" if transcript.language in ["ja", "en"] else "medium"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Language detection failed: {e}",
                "detected_language": "unknown"
            }

class VoiceConversationManager:
    """Manages voice conversation flow with context integration"""
    
    def __init__(self, openai_voice_client: OpenAIVoiceClient, context_tools):
        self.voice_client = openai_voice_client
        self.context_tools = context_tools
        
    def process_voice_question(
        self, 
        audio_data: bytes, 
        trip_id: Optional[str] = None,
        voice_preference: str = "alloy"
    ) -> Dict[str, Any]:
        """Process complete voice interaction: audio in → audio out"""
        
        # Step 1: Speech to Text
        stt_result = self.voice_client.speech_to_text_from_bytes(audio_data)
        
        if not stt_result["success"]:
            return {
                "success": False,
                "error": "音声認識に失敗しました",
                "step_failed": "speech_to_text"
            }
        
        question_text = stt_result["text"]
        detected_language = stt_result.get("language", "ja")
        
        # Step 2: Get contextual answer
        try:
            from enhanced_tools import answer_contextual_question
            
            context_result = answer_contextual_question(question_text, trip_id)
            
            if not context_result.get("context_assembled"):
                answer_text = "申し訳ありません。コンテキストの取得に失敗しました。"
            else:
                # In production, this would use Claude API
                # For now, use mock response
                answer_text = self._generate_mock_response(question_text, context_result)
                
        except Exception as e:
            answer_text = f"申し訳ありません。処理中にエラーが発生しました: {e}"
        
        # Step 3: Text to Speech
        tts_result = self.voice_client.text_to_speech(answer_text, voice=voice_preference)
        
        if not tts_result["success"]:
            return {
                "success": False,
                "error": "音声合成に失敗しました",
                "step_failed": "text_to_speech",
                "recognized_text": question_text,
                "answer_text": answer_text
            }
        
        # Return complete interaction result
        return {
            "success": True,
            "interaction": {
                "question_text": question_text,
                "question_language": detected_language,
                "answer_text": answer_text,
                "audio_data": tts_result["audio_data"],
                "audio_base64": base64.b64encode(tts_result["audio_data"]).decode()
            },
            "context_used": context_result.get("context_assembled", {}) if 'context_result' in locals() else {},
            "processing_time": {
                "stt": stt_result["metadata"]["timestamp"],
                "tts": tts_result["metadata"]["timestamp"]
            }
        }
    
    def _generate_mock_response(self, question: str, context_result: Dict) -> str:
        """Generate mock contextual response (replace with Claude API in production)"""
        
        context = context_result.get("context_assembled", {})
        user_name = context.get("user", {}).get("profile", {}).get("name", "ユーザー")
        location = context.get("location", {}).get("current_location", {}).get("city", "現在地")
        
        if "ぼったくり" in question or "タクシー" in question:
            taxi_rate = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_taxi_rate", "料金情報なし")
            return f"{user_name}さん、{location}のタクシー標準料金は{taxi_rate}です。メーターが動いているか確認してください。"
        
        elif "お腹" in question or "空いた" in question or "食べ" in question:
            food_prefs = context.get("user", {}).get("profile", {}).get("preferences", {}).get("food", ["地元料理"])
            return f"お疲れ様です！{location}で{food_prefs[0]}はいかがですか？予算内で美味しいお店をお探ししますね。"
        
        elif "コーヒー" in question:
            coffee_price = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_coffee_price", "¥300-500")
            return f"{location}のコーヒーの相場は{coffee_price}です。近くのカフェをお探ししましょうか？"
        
        elif "予算" in question:
            trip = context.get("trip", {})
            if trip and trip.get("trip_data"):
                budget = trip["trip_data"].get("budget", {}).get("total", 0)
                currency = trip["trip_data"].get("budget", {}).get("currency", "円")
                return f"現在の旅行予算は{budget}{currency}です。詳細な支出状況をお調べしますか？"
            else:
                return "予算情報を確認中です。具体的に何についてお知りになりたいですか？"
        
        else:
            return f"{user_name}さん、{location}での「{question}」についてお答えします。詳細な情報を確認いたします。"

# Audio file format utilities
def save_audio_sample():
    """Save a sample audio file for testing"""
    import wave
    import numpy as np
    
    # Generate a simple test tone
    sample_rate = 44100
    duration = 2  # seconds
    frequency = 440  # Hz (A note)
    
    t = np.linspace(0, duration, sample_rate * duration)
    audio_data = (np.sin(frequency * 2 * np.pi * t) * 32767).astype(np.int16)
    
    output_path = "/tmp/test_audio.wav"
    with wave.open(output_path, 'w') as wav_file:
        wav_file.setnchannels(1)  # mono
        wav_file.setsampwidth(2)  # 2 bytes per sample
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_data.tobytes())
    
    return output_path