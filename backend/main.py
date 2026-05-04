"""
AURA — Living Digital Presence AI
Main FastAPI Application

Modular backend with engines for:
- AI (Ollama + OpenAI fallback, streaming)
- Memory (short-term, long-term, emotional)
- Identity (persona profiles)
- Persona (blueprint face rendering)
- Voice (cloning + TTS)
- Video (lip-sync generation)
- Hybrid Response (adaptive text/voice/video)
"""

import io
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse

from backend.config import CORS_ORIGINS, TIERS
from backend.models.schemas import (
    ChatRequest,
    ChatResponse,
    TTSRequest,
    BlueprintResponse,
    PersonaCreateRequest,
    PersonaState,
    ResponseMode,
    EmotionType,
    ConsentRequest,
    UsageStats,
    UserTier,
)
from backend.engines.ai_engine import ai_engine
from backend.engines.memory_engine import memory_engine
from backend.engines.identity_engine import identity_engine
from backend.engines.persona_engine import persona_engine
from backend.engines.voice_engine import voice_engine
from backend.engines.video_engine import video_engine
from backend.engines.hybrid_engine import hybrid_engine
from backend.utils.safety import safety_engine
from backend.utils.search import web_search

app = FastAPI(
    title="AURA — Living Digital Presence AI",
    version="2.0.0",
    description="A persistent digital presence with identity, memory, emotion, voice, and visual representation.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory usage tracking
_usage_tracker: dict[str, dict] = {}


def _get_usage(user_id: str, tier: UserTier = UserTier.FREE) -> UsageStats:
    """Get usage stats for a user."""
    today = datetime.now().strftime("%Y-%m-%d")
    key = f"{user_id}:{today}"

    if key not in _usage_tracker:
        _usage_tracker[key] = {"chats": 0}

    tier_config = TIERS[tier.value]
    return UsageStats(
        user_id=user_id,
        tier=tier,
        chats_today=_usage_tracker[key]["chats"],
        chat_limit=tier_config["chat_limit_daily"],
        features={
            "persona_creation": tier_config["persona_creation"],
            "voice_cloning": tier_config["voice_cloning"],
            "video_responses": tier_config["video_responses"],
        },
    )


def _increment_usage(user_id: str):
    """Increment chat usage."""
    today = datetime.now().strftime("%Y-%m-%d")
    key = f"{user_id}:{today}"
    if key not in _usage_tracker:
        _usage_tracker[key] = {"chats": 0}
    _usage_tracker[key]["chats"] += 1


# ===================== CORE ENDPOINTS =====================

@app.get("/")
async def root():
    return {
        "name": "AURA — Living Digital Presence AI",
        "version": "2.0.0",
        "status": "alive",
        "engines": {
            "ai": "active",
            "memory": "active",
            "identity": "active",
            "persona": "active",
            "voice": "active",
            "video": "standby",
            "hybrid": "active",
        },
    }


@app.get("/api/health")
async def health_check():
    ollama_ok = await ai_engine.check_ollama()
    video_ok = await video_engine.is_available()
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ollama_available": ollama_ok,
        "video_available": video_ok,
    }


# ===================== CHAT ENDPOINTS =====================

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with AURA — emotion-aware, memory-enhanced, streaming-ready."""
    # Validate input
    valid, msg = safety_engine.validate_input(request.message)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    # Session management
    session_id = request.session_id or str(uuid.uuid4())
    user_id = session_id  # simplified; in production use auth

    # Usage check
    profile = memory_engine.get_user_profile(user_id)
    usage = _get_usage(user_id, profile.tier)
    if usage.chat_limit > 0 and usage.chats_today >= usage.chat_limit:
        return ChatResponse(
            response="You've reached your daily chat limit. Upgrade to Pro for more conversations.",
            emotion=EmotionType.NEUTRAL,
            response_mode=ResponseMode.TEXT,
            session_id=session_id,
        )

    # Detect emotion from user message
    emotion = memory_engine.detect_emotion_from_text(request.message)
    memory_engine.record_emotion(user_id, emotion, trigger=request.message[:100])

    # Extract and store user info
    memory_engine.extract_user_info(user_id, request.message)

    # Add to short-term memory
    memory_engine.add_interaction(session_id, "user", request.message)

    # Get context
    history = memory_engine.get_recent_context(session_id)
    user_context = memory_engine.get_context_summary(user_id)

    # Detect language
    language = request.language
    if language == "auto":
        language = ai_engine.detect_language(request.message)

    # Search context
    search_context = ""
    sources = []
    if request.use_search:
        search_results = await web_search(request.message)
        if search_results:
            search_context = "\n".join(
                f"{i}. {r['title']}: {r['snippet']}"
                for i, r in enumerate(search_results, 1)
            )
            sources = [r["title"] for r in search_results]

    # Generate AI response
    response_text = await ai_engine.generate(
        request.message,
        history,
        user_context=user_context,
        emotion=emotion,
        language=language,
        search_context=search_context,
    )

    # Apply anti-repetition
    response_text = ai_engine.apply_anti_repetition(response_text, history)

    # Sanitize output
    response_text = safety_engine.sanitize_output(response_text)

    # Store in memory
    memory_engine.add_interaction(session_id, "assistant", response_text)
    _increment_usage(user_id)

    # Determine response mode
    persona = identity_engine.get_default_persona()
    has_voice = persona.voice_profile_id is not None
    mode = await hybrid_engine.determine_response_mode(
        request.message, response_text, emotion, persona.id, has_voice
    )

    # Generate multimodal response if needed
    audio_url = None
    video_url = None
    if mode != ResponseMode.TEXT:
        image_path = identity_engine.get_image_path(persona.id)
        multimodal = await hybrid_engine.generate_multimodal_response(
            response_text, mode, persona.id, language, emotion,
            str(image_path) if image_path else None,
        )
        audio_url = multimodal.get("audio_url")
        video_url = multimodal.get("video_url")
        mode = ResponseMode(multimodal.get("response_mode", mode.value))

    return ChatResponse(
        response=response_text,
        emotion=emotion,
        response_mode=mode,
        audio_url=audio_url,
        video_url=video_url,
        sources=sources if sources else None,
        persona_state=PersonaState.RESPONDING,
        session_id=session_id,
    )


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """Stream chat response token by token."""
    valid, msg = safety_engine.validate_input(request.message)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    session_id = request.session_id or str(uuid.uuid4())
    user_id = session_id

    emotion = memory_engine.detect_emotion_from_text(request.message)
    memory_engine.record_emotion(user_id, emotion)
    memory_engine.extract_user_info(user_id, request.message)
    memory_engine.add_interaction(session_id, "user", request.message)

    history = memory_engine.get_recent_context(session_id)
    user_context = memory_engine.get_context_summary(user_id)
    language = request.language
    if language == "auto":
        language = ai_engine.detect_language(request.message)

    search_context = ""
    if request.use_search:
        search_results = await web_search(request.message)
        if search_results:
            search_context = "\n".join(
                f"{i}. {r['title']}: {r['snippet']}"
                for i, r in enumerate(search_results, 1)
            )

    import json

    async def token_generator():
        full_response = []
        async for token in ai_engine.generate_streaming(
            request.message, history, user_context, emotion, language, search_context
        ):
            full_response.append(token)
            chunk = json.dumps({
                "token": token,
                "done": False,
                "emotion": emotion.value,
                "persona_state": PersonaState.RESPONDING.value,
                "session_id": session_id,
            })
            yield f"data: {chunk}\n\n"

        complete_response = "".join(full_response)
        memory_engine.add_interaction(session_id, "assistant", complete_response)
        _increment_usage(user_id)

        done_chunk = json.dumps({
            "token": "",
            "done": True,
            "emotion": emotion.value,
            "persona_state": PersonaState.IDLE.value,
            "session_id": session_id,
            "full_response": complete_response,
        })
        yield f"data: {done_chunk}\n\n"

    return StreamingResponse(
        token_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ===================== PERSONA ENDPOINTS =====================

@app.post("/api/persona/create")
async def create_persona(
    name: str = Form("AURA"),
    personality_type: str = Form("adaptive"),
    image: Optional[UploadFile] = File(None),
):
    """Create a new persona from an uploaded image."""
    # Safety check
    is_safe, safety_msg = safety_engine.check_impersonation(name)
    if not is_safe:
        raise HTTPException(status_code=400, detail=safety_msg)

    image_data = None
    blueprint_data = None

    if image:
        image_data = await image.read()
        # Generate blueprint face
        blueprint_data = persona_engine.generate_blueprint_face(image_data)

    # Create identity
    persona = identity_engine.create_persona(name, personality_type, image_data)

    return {
        "persona": identity_engine.get_persona_response(persona.id),
        "blueprint": blueprint_data,
        "state_config": persona_engine.get_persona_state_config(PersonaState.IDLE),
    }


@app.get("/api/persona/{persona_id}")
async def get_persona(persona_id: str):
    """Get persona details."""
    response = identity_engine.get_persona_response(persona_id)
    if not response:
        raise HTTPException(status_code=404, detail="Persona not found")

    return {
        "persona": response,
        "state_config": persona_engine.get_persona_state_config(PersonaState.IDLE),
    }


@app.get("/api/persona/{persona_id}/state/{state}")
async def get_persona_state(persona_id: str, state: str):
    """Get animation config for a persona state."""
    try:
        persona_state = PersonaState(state)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid state: {state}")

    return persona_engine.get_persona_state_config(persona_state)


@app.get("/api/personas")
async def list_personas():
    """List all personas."""
    return {"personas": identity_engine.list_personas()}


# ===================== BLUEPRINT ENDPOINT =====================

@app.post("/api/blueprint", response_model=BlueprintResponse)
async def convert_to_blueprint(image: UploadFile = File(...)):
    """Convert uploaded image to futuristic blueprint."""
    try:
        contents = await image.read()
        result = persona_engine.generate_blueprint_face(contents)
        return BlueprintResponse(blueprint_image=result["blueprint_image"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process image: {str(e)}")


# ===================== VOICE ENDPOINTS =====================

@app.post("/api/voice")
async def process_voice(audio: UploadFile = File(...)):
    """Process voice input: transcribe, detect language and emotion."""
    try:
        contents = await audio.read()
        result = await voice_engine.transcribe_audio(contents)
        emotion = memory_engine.detect_emotion_from_text(result["text"])
        return {
            "transcription": result["text"],
            "language": result["language"],
            "emotion": emotion.value,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process voice: {str(e)}")


@app.post("/api/voice/profile")
async def create_voice_profile(
    persona_id: str = Form(...),
    audio: UploadFile = File(...),
    language: str = Form("en"),
    user_id: str = Form("default"),
):
    """Create a voice profile for voice cloning. Requires consent."""
    consent_msg = safety_engine.require_consent(user_id, "voice_cloning")
    if consent_msg:
        return JSONResponse(
            status_code=403,
            content={"consent_required": True, "message": consent_msg},
        )

    contents = await audio.read()
    profile = await voice_engine.create_voice_profile(persona_id, contents, language)
    identity_engine.link_voice_profile(persona_id, profile.id)

    return {
        "voice_profile_id": profile.id,
        "persona_id": persona_id,
        "status": "created",
    }


@app.post("/api/tts")
async def text_to_speech_endpoint(request: TTSRequest):
    """Convert text to speech with emotion-aware voice."""
    try:
        emotion = request.emotion or EmotionType.NEUTRAL
        audio_data = await voice_engine.text_to_speech(
            request.text, request.language or "en", request.persona_id, emotion
        )
        return {"audio": audio_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS error: {str(e)}")


# ===================== CONSENT ENDPOINTS =====================

@app.post("/api/consent")
async def manage_consent(request: ConsentRequest):
    """Record user consent."""
    result = safety_engine.record_consent(
        request.user_id, request.consent_type, request.granted
    )
    return result


@app.get("/api/consent/{user_id}")
async def get_consent_status(user_id: str):
    """Get consent status for a user."""
    consent_types = ["voice_cloning", "data_storage", "persona_creation"]
    return {
        ct: safety_engine.check_consent(user_id, ct)
        for ct in consent_types
    }


# ===================== SEARCH ENDPOINT =====================

@app.post("/api/search")
async def search_web_endpoint(query: str = Form(...)):
    """Search the web."""
    try:
        results = await web_search(query)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


# ===================== MEMORY ENDPOINTS =====================

@app.get("/api/memory/{session_id}")
async def get_memory(session_id: str):
    """Get memory state for a session."""
    profile = memory_engine.get_user_profile(session_id)
    emotion = memory_engine.get_current_emotion(session_id)
    trend = memory_engine.get_emotion_trend(session_id)

    return {
        "user_profile": profile.model_dump(),
        "current_emotion": emotion.value,
        "emotion_trend": trend,
        "recent_context_count": len(memory_engine.get_recent_context(session_id)),
    }


@app.delete("/api/memory/{session_id}")
async def clear_memory(session_id: str):
    """Clear session memory."""
    memory_engine.clear_session(session_id)
    return {"status": "cleared", "session_id": session_id}


# ===================== USAGE / MONETIZATION =====================

@app.get("/api/usage/{user_id}")
async def get_usage_stats(user_id: str):
    """Get usage stats and tier info."""
    profile = memory_engine.get_user_profile(user_id)
    return _get_usage(user_id, profile.tier).model_dump()


# ===================== MAIN =====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
