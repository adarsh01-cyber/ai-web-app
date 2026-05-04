"""
AURA — Hybrid Response Engine
Adaptively selects the best response mode (text/voice/video) based on:
- Message importance and emotion
- Available services
- Performance optimization
"""

from typing import Optional

from backend.models.schemas import ResponseMode, EmotionType
from backend.engines.voice_engine import voice_engine
from backend.engines.video_engine import video_engine


class HybridEngine:
    """Selects optimal response mode for each interaction."""

    async def determine_response_mode(
        self,
        message: str,
        response: str,
        emotion: EmotionType = EmotionType.NEUTRAL,
        persona_id: Optional[str] = None,
        has_voice_profile: bool = False,
        user_preference: Optional[ResponseMode] = None,
    ) -> ResponseMode:
        """
        Determine the best response mode.

        Rules:
        - Quick factual responses → text only (fast)
        - Medium responses with emotion → voice
        - Emotional/important/personal responses → video (if available)
        - Always prefer speed over richness for short responses
        """
        # User preference overrides
        if user_preference:
            return user_preference

        response_length = len(response)
        words = len(response.split())

        # Short, factual responses → text (speed priority)
        if words < 15:
            return ResponseMode.TEXT

        # Check for emotional/important content
        is_emotional = emotion in (
            EmotionType.SAD,
            EmotionType.HAPPY,
            EmotionType.EXCITED,
            EmotionType.ANXIOUS,
        )

        is_important = any(keyword in response.lower() for keyword in [
            "important", "remember", "never forget", "please note",
            "congratulations", "sorry", "i understand", "i care",
        ])

        is_personal = any(keyword in message.lower() for keyword in [
            "how are you", "tell me about yourself", "who are you",
            "i feel", "i'm feeling", "my name",
        ])

        # Video for deeply emotional/personal (if available)
        if (is_emotional or is_personal or is_important) and persona_id:
            video_available = await video_engine.is_available()
            if video_available and has_voice_profile:
                return ResponseMode.VIDEO

        # Voice for medium-length emotional responses
        if (is_emotional or words > 30) and has_voice_profile:
            return ResponseMode.VOICE

        # Default to text
        return ResponseMode.TEXT

    async def generate_multimodal_response(
        self,
        text_response: str,
        mode: ResponseMode,
        persona_id: Optional[str] = None,
        language: str = "en",
        emotion: EmotionType = EmotionType.NEUTRAL,
        persona_image_path: Optional[str] = None,
    ) -> dict:
        """
        Generate the appropriate response format.

        Returns dict with keys: text, audio_url, video_url
        """
        result = {
            "text": text_response,
            "audio_url": None,
            "video_url": None,
            "response_mode": mode.value,
        }

        if mode == ResponseMode.TEXT:
            return result

        # Generate audio for voice/video modes
        if mode in (ResponseMode.VOICE, ResponseMode.VIDEO):
            audio_url = await voice_engine.text_to_speech(
                text_response, language, persona_id, emotion
            )
            result["audio_url"] = audio_url if audio_url else None

            # Generate video if mode is VIDEO and we have audio
            if mode == ResponseMode.VIDEO and audio_url and persona_image_path:
                video_url = await video_engine.generate_lipsync_video(
                    audio_url, persona_image_path
                )
                result["video_url"] = video_url

                # Fallback to voice if video generation fails
                if not video_url:
                    result["response_mode"] = ResponseMode.VOICE.value

        return result


# Singleton
hybrid_engine = HybridEngine()
