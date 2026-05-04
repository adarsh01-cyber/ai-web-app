# AURA — Living Digital Presence AI

A production-ready system that creates a persistent digital presence with identity, memory, emotion, voice, and visual representation. AURA is not a chatbot — it is a system that feels **alive**.

---

## Core Architecture

```
ai-web-app/
├── backend/
│   ├── main.py                    # FastAPI app — all routes
│   ├── config.py                  # Configuration & constants
│   ├── engines/
│   │   ├── ai_engine.py           # Ollama + OpenAI streaming AI
│   │   ├── memory_engine.py       # Short-term, long-term, emotional memory
│   │   ├── identity_engine.py     # Persona profile management
│   │   ├── persona_engine.py      # Blueprint face rendering
│   │   ├── voice_engine.py        # TTS + Coqui XTTS voice cloning
│   │   ├── video_engine.py        # SadTalker/Wav2Lip lip-sync
│   │   └── hybrid_engine.py       # Adaptive text/voice/video selection
│   ├── models/
│   │   └── schemas.py             # Pydantic models
│   ├── utils/
│   │   ├── safety.py              # Consent, validation, ethics
│   │   └── search.py              # Web search integration
│   └── data/                      # Runtime data (gitignored)
│       ├── personas/
│       ├── voices/
│       └── memory/
├── frontend/
│   ├── app/
│   │   ├── components/
│   │   │   ├── PersonaView.tsx     # Canvas-animated blueprint persona
│   │   │   ├── AIChatbot.tsx       # Streaming chat with emotion display
│   │   │   ├── VoiceAssistant.tsx  # Voice input with emotion detection
│   │   │   ├── BlueprintConverter.tsx
│   │   │   └── ui/tabs.tsx
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── package.json
│   ├── next.config.js
│   └── tsconfig.json
├── .env.example
└── requirements.txt
```

---

## Engines

### AI Engine
- **Primary**: Ollama (llama3 or better) — local, free, streaming
- **Fallback**: OpenAI GPT-4o-mini
- Streaming token-by-token responses via SSE
- Context injection (last 10 messages)
- Auto-detect language and respond in same language
- Emotion-aware system prompt shaping
- Anti-repetition logic

### Memory Engine
- **Short-term**: Last 10 interactions per session
- **Long-term**: User name, preferences, patterns, goals (persisted to JSON)
- **Emotional**: Tracks emotion trends, adapts tone over time
- Scalable structure (ready for database migration)

### Identity Engine
- Creates persistent persona profiles from uploaded images
- Stores visual style, personality type, voice profile links
- Persisted to disk (JSON + image files)

### Persona Engine (Core Differentiator)
- Converts uploaded images → stylized blueprint faces
- Multi-layer edge detection with cyan glow
- Neural network line overlays
- Glow region detection for dynamic animation
- **States**: idle (breathing), listening, thinking, responding
- Never static — always shows micro-motion

### Voice Engine
- **Voice Cloning**: Coqui XTTS integration (when available)
- **Fallback**: OpenAI TTS with emotion-aware voice selection
- Multilingual support (Hindi, English, auto-detect)
- Voice profile creation from 10-30 sec samples

### Video Engine
- Lip-sync video generation pipeline
- Supports SadTalker and Wav2Lip backends
- Pipeline: text → TTS → audio → lip-sync video
- Only used for emotional/important responses (hybrid selection)

### Hybrid Response Engine
- Adaptive output selection:
  - Quick factual → **text** (fast)
  - Medium + emotional → **voice**
  - Deeply personal/important → **video** (when available)
- Fallback chain: video → voice → text

---

## Setup

### Prerequisites
- Python 3.10+
- Node.js 20+
- Ollama (recommended) — [Install Ollama](https://ollama.ai)
- OR OpenAI API Key

### Step 1: Install Ollama (Recommended)

```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3
```

### Step 2: Backend Setup

```bash
cd ai-web-app

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

### Step 3: Frontend Setup

```bash
cd frontend
npm install
cd ..
```

---

## Running

### Terminal 1: Backend
```bash
source venv/bin/activate
cd ai-web-app
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
Backend: `http://localhost:8000`

### Terminal 2: Frontend
```bash
cd ai-web-app/frontend
npm run dev
```
Frontend: `http://localhost:3000`

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check (Ollama + video status) |
| `/api/chat` | POST | Chat with memory + emotion |
| `/api/chat/stream` | POST | Streaming chat (SSE) |
| `/api/persona/create` | POST | Create persona from image |
| `/api/persona/{id}` | GET | Get persona details |
| `/api/persona/{id}/state/{state}` | GET | Get animation config |
| `/api/personas` | GET | List all personas |
| `/api/blueprint` | POST | Convert image to blueprint |
| `/api/voice` | POST | Transcribe voice + detect emotion |
| `/api/voice/profile` | POST | Create voice clone profile |
| `/api/tts` | POST | Text-to-speech |
| `/api/consent` | POST | Manage user consent |
| `/api/consent/{user_id}` | GET | Get consent status |
| `/api/memory/{session_id}` | GET | Get memory state |
| `/api/memory/{session_id}` | DELETE | Clear memory |
| `/api/usage/{user_id}` | GET | Usage stats & tier info |
| `/api/search` | POST | Web search |

---

## Monetization Structure

| Feature | Free | Pro | Enterprise |
|---------|------|-----|------------|
| Daily chats | 50 | 500 | Unlimited |
| Memory depth | 5 | 50 | Unlimited |
| Persona creation | No | Yes | Yes |
| Voice cloning | No | Yes | Yes |
| Video responses | No | Yes | Yes |

---

## Safety & Ethics

- User consent required for voice cloning and persona creation
- Input validation and prompt injection detection
- Impersonation prevention (blocks known public figures)
- Output sanitization
- No data shared without consent
- All data deletable by user

---

## Optional: Advanced Features

### Voice Cloning (Coqui XTTS)
```bash
pip install TTS
python -m TTS.server --model_name tts_models/multilingual/multi-dataset/xtts_v2
# Set VOICE_CLONE_ENABLED=true in .env
```

### Video Generation (SadTalker)
```bash
# Follow SadTalker setup: https://github.com/OpenTalker/SadTalker
# Run on port 5003
# Set VIDEO_ENGINE_ENABLED=true in .env
```

---

## Tech Stack

**Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS 4, Canvas API, Radix UI
**Backend**: FastAPI, Pydantic, httpx, Pillow, NumPy
**AI**: Ollama (llama3) / OpenAI GPT-4o-mini
**Voice**: Coqui XTTS / OpenAI TTS + Whisper
**Video**: SadTalker / Wav2Lip
