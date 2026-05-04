"""
AURA — AI Engine
Ollama integration with streaming, context injection, emotion-aware responses.
Falls back to OpenAI if Ollama is unavailable.
"""

import json
import re
from typing import AsyncGenerator, List, Dict, Optional

import httpx

from backend.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OPENAI_API_KEY,
    AURA_SYSTEM_PROMPT,
)
from backend.models.schemas import EmotionType


class AIEngine:
    """Core AI engine with Ollama + OpenAI fallback."""

    def __init__(self):
        self._ollama_available: Optional[bool] = None

    async def check_ollama(self) -> bool:
        """Check if Ollama is running and accessible."""
        if self._ollama_available is not None:
            return self._ollama_available
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
                self._ollama_available = resp.status_code == 200
        except Exception:
            self._ollama_available = False
        return self._ollama_available

    def _build_system_prompt(
        self,
        user_context: str = "",
        emotion: EmotionType = EmotionType.NEUTRAL,
        language: str = "auto",
    ) -> str:
        """Build context-aware system prompt."""
        prompt = AURA_SYSTEM_PROMPT

        if user_context:
            prompt += f"\n\nUser context from memory:\n{user_context}"

        emotion_instructions = {
            EmotionType.FRUSTRATED: "\nThe user seems frustrated. Be calm, patient, solution-focused. Acknowledge their frustration briefly.",
            EmotionType.HAPPY: "\nThe user is in a good mood. Match their positive energy warmly.",
            EmotionType.SAD: "\nThe user seems down. Be gentle, empathetic, and supportive.",
            EmotionType.CURIOUS: "\nThe user is curious. Be engaging, provide interesting details.",
            EmotionType.EXCITED: "\nThe user is excited. Share their enthusiasm appropriately.",
            EmotionType.CONFUSED: "\nThe user is confused. Be extra clear, use simple explanations.",
            EmotionType.ANXIOUS: "\nThe user seems worried. Be reassuring and calming.",
        }
        if emotion in emotion_instructions:
            prompt += emotion_instructions[emotion]

        if language == "hi":
            prompt += "\n\nRespond in Hindi (Devanagari script)."
        elif language != "auto" and language != "en":
            prompt += f"\n\nRespond in the language: {language}."

        return prompt

    async def generate_streaming(
        self,
        message: str,
        history: List[Dict],
        user_context: str = "",
        emotion: EmotionType = EmotionType.NEUTRAL,
        language: str = "auto",
        search_context: str = "",
    ) -> AsyncGenerator[str, None]:
        """Stream response tokens."""
        system_prompt = self._build_system_prompt(user_context, emotion, language)

        messages = [{"role": "system", "content": system_prompt}]
        for msg in history[-20:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

        user_content = message
        if search_context:
            user_content += f"\n\nRelevant web information:\n{search_context}"
        messages.append({"role": "user", "content": user_content})

        if await self.check_ollama():
            async for token in self._stream_ollama(messages):
                yield token
        elif OPENAI_API_KEY:
            async for token in self._stream_openai(messages):
                yield token
        else:
            yield "AURA is running in demo mode. "
            yield "Configure Ollama (recommended) or set OPENAI_API_KEY "
            yield "to enable full AI capabilities."

    async def generate(
        self,
        message: str,
        history: List[Dict],
        user_context: str = "",
        emotion: EmotionType = EmotionType.NEUTRAL,
        language: str = "auto",
        search_context: str = "",
    ) -> str:
        """Generate a complete response (non-streaming)."""
        tokens = []
        async for token in self.generate_streaming(
            message, history, user_context, emotion, language, search_context
        ):
            tokens.append(token)
        return "".join(tokens)

    async def _stream_ollama(self, messages: List[Dict]) -> AsyncGenerator[str, None]:
        """Stream from Ollama API."""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    f"{OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": OLLAMA_MODEL,
                        "messages": messages,
                        "stream": True,
                        "options": {
                            "temperature": 0.7,
                            "top_p": 0.9,
                            "repeat_penalty": 1.2,
                            "num_predict": 500,
                        },
                    },
                ) as response:
                    async for line in response.aiter_lines():
                        if line.strip():
                            try:
                                data = json.loads(line)
                                if "message" in data and "content" in data["message"]:
                                    yield data["message"]["content"]
                                if data.get("done", False):
                                    break
                            except json.JSONDecodeError:
                                continue
        except Exception as e:
            yield f"Error connecting to Ollama: {str(e)}"

    async def _stream_openai(self, messages: List[Dict]) -> AsyncGenerator[str, None]:
        """Stream from OpenAI API."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream(
                    "POST",
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {OPENAI_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "gpt-4o-mini",
                        "messages": messages,
                        "max_tokens": 500,
                        "temperature": 0.7,
                        "stream": True,
                    },
                ) as response:
                    async for line in response.aiter_lines():
                        line = line.strip()
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                delta = data.get("choices", [{}])[0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                continue
        except Exception as e:
            yield f"Error communicating with AI: {str(e)}"

    def detect_language(self, text: str) -> str:
        """Detect language from text content."""
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        if hindi_chars > len(text) * 0.2:
            return "hi"

        # Check for other scripts
        cjk_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        if cjk_chars > len(text) * 0.2:
            return "zh"

        arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06ff')
        if arabic_chars > len(text) * 0.2:
            return "ar"

        return "en"

    def apply_anti_repetition(self, response: str, history: List[Dict]) -> str:
        """Check and reduce repetitive patterns in responses."""
        if not history:
            return response

        last_responses = [
            msg["content"] for msg in history[-6:]
            if msg["role"] == "assistant"
        ]

        for prev in last_responses:
            # Check for exact repeated sentences
            prev_sentences = set(s.strip() for s in prev.split('.') if s.strip())
            resp_sentences = [s.strip() for s in response.split('.') if s.strip()]

            filtered = []
            for sentence in resp_sentences:
                if sentence not in prev_sentences:
                    filtered.append(sentence)
                # If filtered becomes empty, keep the response as-is
            if filtered:
                response = '. '.join(filtered)
                if not response.endswith('.'):
                    response += '.'

        return response


# Singleton
ai_engine = AIEngine()
