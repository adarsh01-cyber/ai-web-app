"""
AURA — Video / Lip-Sync Engine
Hybrid video generation pipeline: text → TTS → audio → lip-sync video.
Uses SadTalker or Wav2Lip when available.
"""

import base64
import uuid
from pathlib import Path
from typing import Optional

import httpx

from backend.config import VIDEO_ENGINE_ENABLED, DATA_DIR


class VideoEngine:
    """Handles lip-sync video generation."""

    def __init__(self):
        self._output_dir = DATA_DIR / "videos"
        self._output_dir.mkdir(parents=True, exist_ok=True)

    async def generate_lipsync_video(
        self,
        audio_base64: str,
        persona_image_path: Optional[str] = None,
    ) -> Optional[str]:
        """
        Generate a lip-sync video from audio and a persona image.

        Pipeline: audio → lip-sync model → video

        Returns base64-encoded video data URL, or None if unavailable.
        """
        if not VIDEO_ENGINE_ENABLED:
            return None

        if not persona_image_path:
            return None

        try:
            # Decode audio
            audio_data = self._decode_audio(audio_base64)
            if not audio_data:
                return None

            # Save temp files
            video_id = uuid.uuid4().hex[:12]
            temp_audio = self._output_dir / f"{video_id}_audio.wav"
            temp_audio.write_bytes(audio_data)

            # Try SadTalker first, then Wav2Lip
            video_path = await self._sadtalker_generate(
                str(persona_image_path), str(temp_audio), video_id
            )

            if not video_path:
                video_path = await self._wav2lip_generate(
                    str(persona_image_path), str(temp_audio), video_id
                )

            if video_path and Path(video_path).exists():
                video_data = Path(video_path).read_bytes()
                return f"data:video/mp4;base64,{base64.b64encode(video_data).decode()}"

        except Exception:
            pass

        return None

    async def _sadtalker_generate(
        self,
        image_path: str,
        audio_path: str,
        video_id: str,
    ) -> Optional[str]:
        """Generate video using SadTalker API."""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    "http://localhost:5003/api/generate",
                    json={
                        "source_image": image_path,
                        "driven_audio": audio_path,
                        "result_dir": str(self._output_dir),
                    },
                )
                if response.status_code == 200:
                    result = response.json()
                    return result.get("video_path")
        except Exception:
            pass
        return None

    async def _wav2lip_generate(
        self,
        image_path: str,
        audio_path: str,
        video_id: str,
    ) -> Optional[str]:
        """Generate video using Wav2Lip API."""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    "http://localhost:5004/api/generate",
                    json={
                        "face": image_path,
                        "audio": audio_path,
                        "outfile": str(self._output_dir / f"{video_id}.mp4"),
                    },
                )
                if response.status_code == 200:
                    result = response.json()
                    return result.get("output_path")
        except Exception:
            pass
        return None

    def _decode_audio(self, audio_base64: str) -> Optional[bytes]:
        """Decode base64 audio data URL."""
        try:
            if "base64," in audio_base64:
                audio_base64 = audio_base64.split("base64,")[1]
            return base64.b64decode(audio_base64)
        except Exception:
            return None

    async def is_available(self) -> bool:
        """Check if any video generation service is available."""
        if not VIDEO_ENGINE_ENABLED:
            return False

        for port, name in [(5003, "SadTalker"), (5004, "Wav2Lip")]:
            try:
                async with httpx.AsyncClient(timeout=2.0) as client:
                    resp = await client.get(f"http://localhost:{port}/health")
                    if resp.status_code == 200:
                        return True
            except Exception:
                continue
        return False


# Singleton
video_engine = VideoEngine()
