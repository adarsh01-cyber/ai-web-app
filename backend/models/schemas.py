"""
AURA — Pydantic Models / Schemas
"""

from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from enum import Enum


class EmotionType(str, Enum):
    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    FRUSTRATED = "frustrated"
    CURIOUS = "curious"
    EXCITED = "excited"
    CONFUSED = "confused"
    ANXIOUS = "anxious"


class ResponseMode(str, Enum):
    TEXT = "text"
    VOICE = "voice"
    VIDEO = "video"


class PersonaState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    RESPONDING = "responding"


class UserTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


# ---- Chat Models ----

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    language: Optional[str] = "auto"
    use_search: Optional[bool] = False
    persona_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    emotion: EmotionType = EmotionType.NEUTRAL
    response_mode: ResponseMode = ResponseMode.TEXT
    audio_url: Optional[str] = None
    video_url: Optional[str] = None
    sources: Optional[List[str]] = None
    persona_state: PersonaState = PersonaState.RESPONDING
    session_id: str = ""


class StreamChunk(BaseModel):
    token: str
    done: bool = False
    emotion: Optional[EmotionType] = None
    persona_state: Optional[PersonaState] = None


# ---- Identity / Persona Models ----

class PersonaProfile(BaseModel):
    id: str
    name: str = "AURA"
    visual_style: str = "blueprint"
    personality_type: str = "adaptive"
    voice_profile_id: Optional[str] = None
    image_hash: Optional[str] = None
    created_at: str = ""
    traits: Dict[str, float] = Field(default_factory=lambda: {
        "warmth": 0.7,
        "directness": 0.6,
        "humor": 0.4,
        "formality": 0.3,
        "empathy": 0.8,
    })


class PersonaCreateRequest(BaseModel):
    name: Optional[str] = "AURA"
    personality_type: Optional[str] = "adaptive"


class IdentityResponse(BaseModel):
    persona_id: str
    name: str
    visual_style: str
    personality_type: str
    has_voice: bool = False
    has_image: bool = False


# ---- Memory Models ----

class MemoryEntry(BaseModel):
    key: str
    value: str
    category: str = "general"
    confidence: float = 1.0
    timestamp: str = ""


class EmotionRecord(BaseModel):
    emotion: EmotionType
    intensity: float = 0.5
    timestamp: str = ""
    trigger: Optional[str] = None


class UserProfile(BaseModel):
    user_id: str
    name: Optional[str] = None
    preferred_language: str = "en"
    tier: UserTier = UserTier.FREE
    preferences: Dict[str, str] = Field(default_factory=dict)
    goals: List[str] = Field(default_factory=list)
    patterns: List[str] = Field(default_factory=list)
    emotion_baseline: EmotionType = EmotionType.NEUTRAL


# ---- Voice Models ----

class VoiceProfile(BaseModel):
    id: str
    persona_id: str
    sample_path: Optional[str] = None
    language: str = "en"
    created_at: str = ""


class TTSRequest(BaseModel):
    text: str
    language: Optional[str] = "en"
    persona_id: Optional[str] = None
    emotion: Optional[EmotionType] = None


class VoiceResponse(BaseModel):
    transcription: str
    language: str
    emotion: EmotionType = EmotionType.NEUTRAL


# ---- Blueprint / Image Models ----

class BlueprintResponse(BaseModel):
    blueprint_image: str
    persona_id: Optional[str] = None


# ---- Search Models ----

class SearchResponse(BaseModel):
    results: List[Dict]


# ---- Monetization Models ----

class UsageStats(BaseModel):
    user_id: str
    tier: UserTier
    chats_today: int = 0
    chat_limit: int = 50
    features: Dict[str, bool] = Field(default_factory=dict)


class UpgradePrompt(BaseModel):
    feature: str
    message: str
    current_tier: UserTier
    required_tier: UserTier


# ---- Consent Models ----

class ConsentRequest(BaseModel):
    user_id: str
    consent_type: str  # "voice_cloning", "data_storage", "persona_creation"
    granted: bool = False


class ConsentResponse(BaseModel):
    consent_type: str
    granted: bool
    timestamp: str
