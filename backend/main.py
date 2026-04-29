"""
AI Nexus Backend - FastAPI Application
Features: Blueprint Conversion, Voice Assistant, AI Chatbot with TTS
"""

import os
import io
import base64
import json
import uuid
from typing import List, Dict, Optional
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw
import numpy as np
import httpx
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Nexus API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== CONFIG =====================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

# In-memory chat history storage
chat_sessions: Dict[str, List[Dict]] = {}

# ===================== MODELS =====================
class ChatRequest(BaseModel):
    message: str
    language: Optional[str] = "en"
    history: Optional[List[Dict]] = None
    use_search: Optional[bool] = False

class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[str]] = None

class TTSRequest(BaseModel):
    text: str
    language: Optional[str] = "en"

class VoiceResponse(BaseModel):
    transcription: str
    language: str

class BlueprintResponse(BaseModel):
    blueprint_image: str

class SearchResponse(BaseModel):
    results: List[Dict]

# ===================== HELPERS =====================
def pil_to_base64(img: Image.Image, format: str = "PNG") -> str:
    """Convert PIL Image to base64 string."""
    buffered = io.BytesIO()
    img.save(buffered, format=format)
    return f"data:image/{format.lower()};base64," + base64.b64encode(buffered.getvalue()).decode()

def create_blueprint_effect(image: Image.Image) -> Image.Image:
    """Convert image to futuristic blueprint style."""
    # Convert to RGB if necessary
    if image.mode != "RGB":
        image = image.convert("RGB")

    # Resize to manageable size
    max_size = 768
    ratio = min(max_size / image.width, max_size / image.height)
    if ratio < 1:
        new_size = (int(image.width * ratio), int(image.height * ratio))
        image = image.resize(new_size, Image.LANCZOS)

    # Convert to grayscale
    gray = ImageOps.grayscale(image)

    # Enhance edges
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edges = ImageEnhance.Contrast(edges).enhance(2.5)

    # Create blueprint background (dark blue)
    blueprint = Image.new("RGB", gray.size, (5, 15, 40))

    # Create cyan lines from edges
    edges_array = np.array(edges)
    lines = Image.fromarray(edges_array)

    # Convert edges to cyan color
    lines_rgb = lines.convert("RGB")
    lines_array = np.array(lines_rgb)

    # Create cyan-tinted edges
    cyan_lines = np.zeros_like(lines_array)
    cyan_lines[:, :, 0] = np.clip(lines_array[:, :, 0] * 0.1, 0, 255).astype(np.uint8)  # R
    cyan_lines[:, :, 1] = np.clip(lines_array[:, :, 1] * 0.8, 0, 255).astype(np.uint8)  # G
    cyan_lines[:, :, 2] = np.clip(lines_array[:, :, 2] * 1.0, 0, 255).astype(np.uint8)  # B

    cyan_img = Image.fromarray(cyan_lines)

    # Composite
    blueprint = Image.blend(blueprint, cyan_img, alpha=0.85)

    # Add subtle grid overlay
    grid = Image.new("RGBA", blueprint.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(grid)

    # Draw grid lines
    grid_spacing = 40
    grid_color = (0, 200, 255, 15)

    for x in range(0, blueprint.width, grid_spacing):
        draw.line([(x, 0), (x, blueprint.height)], fill=grid_color, width=1)
    for y in range(0, blueprint.height, grid_spacing):
        draw.line([(0, y), (blueprint.width, y)], fill=grid_color, width=1)

    # Add corner markers
    corner_size = 30
    corner_color = (0, 243, 255, 80)
    w, h = blueprint.width, blueprint.height
    # Top-left
    draw.line([(10, 10), (10 + corner_size, 10)], fill=corner_color, width=2)
    draw.line([(10, 10), (10, 10 + corner_size)], fill=corner_color, width=2)
    # Top-right
    draw.line([(w - 10 - corner_size, 10), (w - 10, 10)], fill=corner_color, width=2)
    draw.line([(w - 10, 10), (w - 10, 10 + corner_size)], fill=corner_color, width=2)
    # Bottom-left
    draw.line([(10, h - 10), (10 + corner_size, h - 10)], fill=corner_color, width=2)
    draw.line([(10, h - 10 - corner_size), (10, h - 10)], fill=corner_color, width=2)
    # Bottom-right
    draw.line([(w - 10 - corner_size, h - 10), (w - 10, h - 10)], fill=corner_color, width=2)
    draw.line([(w - 10, h - 10 - corner_size), (w - 10, h - 10)], fill=corner_color, width=2)

    # Add text annotations
    try:
        draw.text((15, 15), "AI NEXUS BLUEPRINT", fill=(0, 243, 255, 100))
        draw.text((15, h - 25), f"SCALE: 1:100 | ID: {uuid.uuid4().hex[:8].upper()}", fill=(0, 243, 255, 80))
    except:
        pass

    blueprint = Image.alpha_composite(blueprint.convert("RGBA"), grid).convert("RGB")

    # Enhance overall contrast
    blueprint = ImageEnhance.Contrast(blueprint).enhance(1.3)
    blueprint = ImageEnhance.Sharpness(blueprint).enhance(1.5)

    return blueprint

async def web_search(query: str) -> List[Dict]:
    """Perform web search using SerpAPI."""
    if not SERPAPI_KEY:
        return []

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://serpapi.com/search",
                params={
                    "q": query,
                    "api_key": SERPAPI_KEY,
                    "engine": "google",
                    "num": 3,
                }
            )
            data = response.json()
            results = []
            for result in data.get("organic_results", [])[:3]:
                results.append({
                    "title": result.get("title", ""),
                    "snippet": result.get("snippet", ""),
                    "link": result.get("link", ""),
                })
            return results
    except Exception:
        return []

async def chat_with_llm(message: str, history: List[Dict], use_search: bool = False) -> Dict:
    """Chat with LLM using OpenAI API."""
    if not OPENAI_API_KEY:
        return {
            "response": "I am running in demo mode without an API key. Please set OPENAI_API_KEY in your .env file to enable full AI capabilities. You can get one from https://platform.openai.com/api-keys",
            "sources": []
        }

    # Build messages
    messages_payload = [
        {"role": "system", "content": "You are a helpful AI assistant. Provide concise, accurate responses. If the user asks in Hindi, respond in Hindi. Keep responses under 300 words."}
    ]

    # Add history
    for msg in history[-6:]:
        messages_payload.append({"role": msg["role"], "content": msg["content"]})

    # Add search results if enabled
    search_context = ""
    sources = []
    if use_search:
        search_results = await web_search(message)
        if search_results:
            search_context = "\n\nWeb search results:\n"
            for i, result in enumerate(search_results, 1):
                search_context += f"{i}. {result['title']}: {result['snippet']}\n"
                sources.append(result['title'])

    messages_payload.append({
        "role": "user",
        "content": message + search_context
    })

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": messages_payload,
                    "max_tokens": 500,
                    "temperature": 0.7,
                }
            )
            data = response.json()

            if "choices" in data and len(data["choices"]) > 0:
                return {
                    "response": data["choices"][0]["message"]["content"],
                    "sources": sources
                }
            else:
                error_msg = data.get("error", {}).get("message", "Unknown error")
                return {"response": f"Error: {error_msg}", "sources": []}
    except Exception as e:
        return {"response": f"Error communicating with AI: {str(e)}", "sources": []}

async def transcribe_audio(audio_data: bytes) -> Dict:
    """Transcribe audio using OpenAI Whisper API."""
    if not OPENAI_API_KEY:
        return {"text": "Demo mode: No API key configured. Please set OPENAI_API_KEY in your .env file.", "language": "en"}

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

            # Simple language detection
            hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
            language = "hi" if hindi_chars > len(text) * 0.3 else "en"

            return {"text": text, "language": language}
    except Exception as e:
        return {"text": f"Error: {str(e)}", "language": "en"}

async def text_to_speech(text: str, language: str = "en") -> str:
    """Convert text to speech using OpenAI TTS API."""
    if not OPENAI_API_KEY:
        return ""

    try:
        # Truncate text if too long
        if len(text) > 4000:
            text = text[:4000] + "..."

        voice = "alloy"
        if language == "hi":
            voice = "nova"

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
                }
            )

            audio_data = response.content
            return f"data:audio/mp3;base64,{base64.b64encode(audio_data).decode()}"
    except Exception:
        return ""

# ===================== API ENDPOINTS =====================

@app.get("/")
async def root():
    return {"message": "AI Nexus API is running", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/blueprint", response_model=BlueprintResponse)
async def convert_to_blueprint(image: UploadFile = File(...)):
    """Convert uploaded image to futuristic blueprint."""
    try:
        contents = await image.read()
        img = Image.open(io.BytesIO(contents))
        blueprint = create_blueprint_effect(img)
        base64_image = pil_to_base64(blueprint)
        return BlueprintResponse(blueprint_image=base64_image)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process image: {str(e)}")

@app.post("/api/voice", response_model=VoiceResponse)
async def process_voice(audio: UploadFile = File(...)):
    """Process voice input: transcribe and detect language."""
    try:
        contents = await audio.read()
        result = await transcribe_audio(contents)
        return VoiceResponse(
            transcription=result["text"],
            language=result["language"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process voice: {str(e)}")

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with AI assistant."""
    try:
        history = request.history or []
        result = await chat_with_llm(
            request.message,
            history,
            use_search=request.use_search or False
        )
        return ChatResponse(
            response=result["response"],
            sources=result.get("sources")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@app.post("/api/tts")
async def text_to_speech_endpoint(request: TTSRequest):
    """Convert text to speech."""
    try:
        audio_data = await text_to_speech(request.text, request.language)
        return {"audio": audio_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS error: {str(e)}")

@app.post("/api/search")
async def search_web(query: str = Form(...)):
    """Search the web."""
    try:
        results = await web_search(query)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

# ===================== MAIN =====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
