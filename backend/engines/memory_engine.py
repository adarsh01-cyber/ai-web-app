"""
AURA — Memory Engine
Implements short-term, long-term, and emotional memory systems.
Scalable structure ready for future database integration.
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

from backend.config import (
    MEMORY_DIR,
    SHORT_TERM_MEMORY_SIZE,
    LONG_TERM_MEMORY_MAX,
    EMOTION_HISTORY_SIZE,
)
from backend.models.schemas import (
    MemoryEntry,
    EmotionRecord,
    EmotionType,
    UserProfile,
)


class MemoryEngine:
    """Manages all memory systems for AURA."""

    def __init__(self):
        self._short_term: Dict[str, List[Dict]] = {}
        self._long_term: Dict[str, UserProfile] = {}
        self._emotions: Dict[str, List[EmotionRecord]] = {}
        self._load_persisted_memory()

    def _load_persisted_memory(self):
        """Load persisted long-term memory from disk."""
        memory_file = MEMORY_DIR / "long_term.json"
        if memory_file.exists():
            try:
                data = json.loads(memory_file.read_text())
                for user_id, profile_data in data.items():
                    self._long_term[user_id] = UserProfile(**profile_data)
            except (json.JSONDecodeError, Exception):
                pass

    def _persist_long_term(self):
        """Save long-term memory to disk."""
        memory_file = MEMORY_DIR / "long_term.json"
        data = {}
        for user_id, profile in self._long_term.items():
            data[user_id] = profile.model_dump()
        memory_file.write_text(json.dumps(data, indent=2, default=str))

    # ---- Short-term Memory ----

    def add_interaction(self, session_id: str, role: str, content: str):
        """Add a message to short-term memory."""
        if session_id not in self._short_term:
            self._short_term[session_id] = []

        self._short_term[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        })

        # Keep only last N interactions
        if len(self._short_term[session_id]) > SHORT_TERM_MEMORY_SIZE * 2:
            self._short_term[session_id] = self._short_term[session_id][-SHORT_TERM_MEMORY_SIZE * 2:]

    def get_recent_context(self, session_id: str, count: int = SHORT_TERM_MEMORY_SIZE) -> List[Dict]:
        """Get the last N interactions for context injection."""
        history = self._short_term.get(session_id, [])
        return history[-count * 2:]  # count exchanges = count*2 messages

    def clear_session(self, session_id: str):
        """Clear short-term memory for a session."""
        self._short_term.pop(session_id, None)

    # ---- Long-term Memory ----

    def get_user_profile(self, user_id: str) -> UserProfile:
        """Get or create a user profile."""
        if user_id not in self._long_term:
            self._long_term[user_id] = UserProfile(user_id=user_id)
            self._persist_long_term()
        return self._long_term[user_id]

    def update_user_profile(self, user_id: str, **kwargs):
        """Update user profile fields."""
        profile = self.get_user_profile(user_id)
        for key, value in kwargs.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        self._long_term[user_id] = profile
        self._persist_long_term()

    def extract_user_info(self, user_id: str, message: str):
        """Extract and store user information from messages."""
        profile = self.get_user_profile(user_id)

        # Extract name patterns
        name_patterns = [
            r"(?:my name is|i'm|i am|call me)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            r"(?:मेरा नाम|मैं)\s+(\S+)",
        ]
        for pattern in name_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                profile.name = match.group(1).strip()
                break

        # Detect language preference
        hindi_chars = sum(1 for c in message if '\u0900' <= c <= '\u097F')
        if hindi_chars > len(message) * 0.3:
            profile.preferred_language = "hi"
        else:
            profile.preferred_language = "en"

        # Extract preferences (simple keyword detection)
        pref_patterns = {
            "topic_interest": r"(?:i (?:like|love|enjoy|prefer)|interested in)\s+(.+?)(?:\.|$)",
            "communication_style": r"(?:i prefer|please be)\s+(brief|detailed|formal|casual|direct)",
        }
        for key, pattern in pref_patterns.items():
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                profile.preferences[key] = match.group(1).strip()

        # Extract goals
        goal_patterns = [
            r"(?:i want to|i need to|my goal is to|help me)\s+(.+?)(?:\.|$)",
        ]
        for pattern in goal_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                goal = match.group(1).strip()
                if goal not in profile.goals:
                    profile.goals.append(goal)
                    if len(profile.goals) > 10:
                        profile.goals = profile.goals[-10:]

        self._long_term[user_id] = profile
        self._persist_long_term()

    def get_context_summary(self, user_id: str) -> str:
        """Generate a context summary for the AI from long-term memory."""
        profile = self.get_user_profile(user_id)
        parts = []

        if profile.name:
            parts.append(f"User's name: {profile.name}")
        if profile.preferred_language != "en":
            parts.append(f"Preferred language: {profile.preferred_language}")
        if profile.preferences:
            prefs = ", ".join(f"{k}: {v}" for k, v in profile.preferences.items())
            parts.append(f"Preferences: {prefs}")
        if profile.goals:
            parts.append(f"Goals: {', '.join(profile.goals[-3:])}")
        if profile.patterns:
            parts.append(f"Patterns: {', '.join(profile.patterns[-3:])}")

        emotion_summary = self.get_emotion_trend(user_id)
        if emotion_summary:
            parts.append(f"Recent emotional trend: {emotion_summary}")

        return "\n".join(parts) if parts else ""

    # ---- Emotional Memory ----

    def record_emotion(self, user_id: str, emotion: EmotionType, intensity: float = 0.5, trigger: Optional[str] = None):
        """Record an emotional state."""
        if user_id not in self._emotions:
            self._emotions[user_id] = []

        record = EmotionRecord(
            emotion=emotion,
            intensity=intensity,
            timestamp=datetime.now().isoformat(),
            trigger=trigger,
        )
        self._emotions[user_id].append(record)

        if len(self._emotions[user_id]) > EMOTION_HISTORY_SIZE:
            self._emotions[user_id] = self._emotions[user_id][-EMOTION_HISTORY_SIZE:]

    def get_current_emotion(self, user_id: str) -> EmotionType:
        """Get the most recent emotional state."""
        emotions = self._emotions.get(user_id, [])
        if not emotions:
            return EmotionType.NEUTRAL
        return emotions[-1].emotion

    def get_emotion_trend(self, user_id: str) -> str:
        """Analyze emotional trend over recent interactions."""
        emotions = self._emotions.get(user_id, [])
        if len(emotions) < 2:
            return ""

        recent = emotions[-5:]
        emotion_counts: Dict[str, int] = {}
        for e in recent:
            emotion_counts[e.emotion.value] = emotion_counts.get(e.emotion.value, 0) + 1

        dominant = max(emotion_counts, key=emotion_counts.get)  # type: ignore
        if dominant == "neutral":
            return "stable and neutral"
        return f"trending {dominant}"

    def detect_emotion_from_text(self, text: str) -> EmotionType:
        """Simple rule-based emotion detection from text."""
        text_lower = text.lower()

        # Frustration indicators
        frustration_words = ["frustrated", "annoying", "broken", "doesn't work", "hate", "terrible", "awful", "ugh", "fix"]
        if any(w in text_lower for w in frustration_words):
            return EmotionType.FRUSTRATED

        # Happiness indicators
        happy_words = ["happy", "great", "awesome", "love it", "perfect", "amazing", "wonderful", "thank", "thanks"]
        if any(w in text_lower for w in happy_words):
            return EmotionType.HAPPY

        # Sadness indicators
        sad_words = ["sad", "depressed", "lonely", "miss", "lost", "disappointing", "upset"]
        if any(w in text_lower for w in sad_words):
            return EmotionType.SAD

        # Curiosity indicators
        curious_words = ["how", "why", "what if", "wonder", "curious", "interesting", "tell me"]
        if any(w in text_lower for w in curious_words):
            return EmotionType.CURIOUS

        # Excitement indicators
        excited_words = ["excited", "can't wait", "omg", "wow", "incredible", "!!", "so cool"]
        if any(w in text_lower for w in excited_words):
            return EmotionType.EXCITED

        # Confusion indicators
        confused_words = ["confused", "don't understand", "what do you mean", "unclear", "lost", "huh"]
        if any(w in text_lower for w in confused_words):
            return EmotionType.CONFUSED

        # Anxiety indicators
        anxious_words = ["worried", "anxious", "nervous", "scared", "afraid", "stress"]
        if any(w in text_lower for w in anxious_words):
            return EmotionType.ANXIOUS

        return EmotionType.NEUTRAL


# Singleton instance
memory_engine = MemoryEngine()
