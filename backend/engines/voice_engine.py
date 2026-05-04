"""
AURA — Voice Engine
Voice cloning integration (Coqui XTTS) with fallback to OpenAI TTS.
Supports multilingual speech and emotion tone variation.
"""

import base64
import io
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import httpx

from backend.config import (
    OPENAI_API_KEY,
    VOICES_DIR,
    VOICE_CLONE_ENABLED,
    COQUI_MODEL,
)
from backend.models.schemas import VoiceProfile, EmotionType


class VoiceEngine:
    """Handles TTS, voice cloning, and voice profile management."""

    def __init__(self):
        self._profiles: dict[str, VoiceProfile] = {}
        self._load_profiles()

    def _load_profiles(self):
        """Load voice profiles from disk."""
        profiles_file = VOICES_DIR / "profiles.json"
        if profiles_file.exists():
            try:
                data = json.loads(profiles_file.read_text())
                for vid, vdata in data.items():
                    self._profiles[vid] = VoiceProfile(**vdata)
            except (json.JSONDecodeError, Exception):
                pass

    def _persist_profiles(self):
        """Save voice profiles to disk."""
        profiles_file = VOICES_DIR / "profiles.json"
        data = {vid: v.model_dump() for vid, v in self._profiles.items()}
        profiles_file.write_text(json.dumps(data, indent=2, default=str))

    async def create_voice_profile(
        self,
        persona_id: str,
        audio_data: bytes,
        language: str = "en",
    ) -> VoiceProfile:
        """Create a voice profile from an audio sample (10-30 seconds)."""
        voice_id = f"voice_{uuid.uuid4().hex[:12]}"

        # Save the voice sample
        sample_path = VOICES_DIR / f"{voice_id}_sample.wav"
        sample_path.write_bytes(audio_data)

        profile = VoiceProfile(
            id=voice_id,
            persona_id=persona_id,
            sample_path=str(sample_path),
            language=language,
            created_at=datetime.now().isoformat(),
        )

        self._profiles[voice_id] = profile
        self._persist_profiles()
        return profile

    def get_voice_profile(self, voice_id: str) -> Optional[VoiceProfile]:
        """Get a voice profile by ID."""
        return self._profiles.get(voice_id)

    def get_profile_for_persona(self, persona_id: str) -> Optional[VoiceProfile]:
        """Get voice profile associated with a persona."""
        for profile in self._profiles.values():
            if profile.persona_id == persona_id:
                return profile
        return None

    async def text_to_speech(
        self,
        text: str,
        language: str = "en",
        persona_id: Optional[str] = None,
        emotion: EmotionType = EmotionType.NEUTRAL,
    ) -> str:
        """Convert text to speech. Returns base64-encoded audio data URL."""
        # Truncate if too long
        if len(text) > 4000:
            text = text[:4000] + "..."

        # Try voice cloning if a persona has a voice profile
        if persona_id and VOICE_CLONE_ENABLED:
            profile = self.get_profile_for_persona(persona_id)
            if profile and profile.sample_path:
                cloned_audio = await self._clone_voice_tts(text, profile, language, emotion)
                if cloned_audio:
                    return cloned_audio

        # Fallback to OpenAI TTS
        if OPENAI_API_KEY:
            return await self._openai_tts(text, language, emotion)

        # Fallback to browser TTS (return empty, frontend will use Web Speech API)
        return ""

    async def _clone_voice_tts(
        self,
        text: str,
        profile: VoiceProfile,
        language: str,
        emotion: EmotionType,
    ) -> Optional[str]:
        """Generate speech using Coqui XTTS voice cloning."""
        try:
            # Coqui TTS server endpoint (expected to run on port 5002)
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "http://localhost:5002/api/tts",
                    json={
                        "text": text,
                        "speaker_wav": profile.sample_path,
                        "language": language,
                    },
                )
                if response.status_code == 200:
                    audio_data = response.content
                    return f"data:audio/wav;base64,{base64.b64encode(audio_data).decode()}"
        except Exception:
            pass
        return None

    async def _openai_tts(
        self,
        text: str,
        language: str = "en",
        emotion: EmotionType = EmotionType.NEUTRAL,
    ) -> str:
        """Generate speech using OpenAI TTS API with emotion-aware voice selection."""
        voice_map = {
            "en": {
                EmotionType.NEUTRAL: "alloy",
                EmotionType.HAPPY: "nova",
                EmotionType.SAD: "onyx",
                EmotionType.EXCITED: "shimmer",
                EmotionType.FRUSTRATED: "echo",
                EmotionType.CURIOUS: "fable",
            },
            "hi": {
                EmotionType.NEUTRAL: "nova",
            },
        }

        lang_voices = voice_map.get(language, voice_map["en"])
        voice = lang_voices.get(emotion, lang_voices.get(EmotionType.NEUTRAL, "alloy"))

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    "https://api.openai.com/v1/audio/speech",
                    headers={
                        "Authorization": f"Bearer {OPENAI_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "tts-1",
                        "input": text,
                        "voice": voice,
                    },
                )
                audio_data = response.content
                return f"data:audio/mp3;base64,{base64.b64encode(audio_data).decode()}"
        except Exception:
            return ""

    async def transcribe_audio(self, audio_data: bytes) -> dict:
        """Transcribe audio using OpenAI Whisper API."""
        if not OPENAI_API_KEY:
            return {
                "text": "Demo mode: Configure Ollama or set OPENAI_API_KEY for voice features.",
                "language": "en",
            }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                files = {"file": ("audio.webm", io.BytesIO(audio_data), "audio/webm")}
                data = {"model": "whisper-1"}

                response = await client.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
                    files=files,
                    data=data,
                )

                result = response.json()
                text = result.get("text", "")

                hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
                language = "hi" if hindi_chars > len(text) * 0.3 else "en"

                return {"text": text, "language": language}
        except Exception as e:
            return {"text": f"Error: {str(e)}", "language": "en"}


# Singleton
voice_engine = VoiceEngine()
