# AI Nexus - Futuristic AI Web Application

A complete full-stack AI web application with:
- **Image Upload** → Convert to futuristic blueprint
- **Voice Assistant** (Hindi + English auto-detect)
- **AI Chatbot** (with memory + internet search)
- **Text-to-Speech** response

---

## 📁 Folder Structure

```
ai-web-app/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI backend
│   ├── models/
│   │   └── __init__.py
│   └── utils/
│       └── __init__.py
├── frontend/
│   ├── app/
│   │   ├── api/             # API route handlers
│   │   │   ├── blueprint/
│   │   │   ├── chat/
│   │   │   ├── search/
│   │   │   ├── tts/
│   │   │   └── voice/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   │   └── tabs.tsx
│   │   │   ├── AIChatbot.tsx
│   │   │   ├── BlueprintConverter.tsx
│   │   │   └── VoiceAssistant.tsx
│   │   ├── lib/
│   │   │   └── utils.ts
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── public/
│   ├── next.config.js
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── tsconfig.json
├── .env.example
└── requirements.txt
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js 20+
- OpenAI API Key (get from https://platform.openai.com/api-keys)

### Step 1: Clone/Extract the project

```bash
cd ai-web-app
```

### Step 2: Setup Backend

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

### Step 3: Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Go back to root
cd ..
```

---

## ▶️ Running the Application

### Terminal 1: Start Backend

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Start FastAPI server
python backend/main.py
```
Backend will run at: `http://localhost:8000`

### Terminal 2: Start Frontend

```bash
cd frontend

# Start Next.js dev server
npm run dev
```
Frontend will run at: `http://localhost:3000`

---

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/blueprint` | POST | Convert image to blueprint |
| `/api/voice` | POST | Transcribe voice audio |
| `/api/chat` | POST | AI chat with memory |
| `/api/tts` | POST | Text to speech |
| `/api/search` | POST | Web search |

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | For Chat, TTS, Whisper |
| `SERPAPI_KEY` | No | For web search feature |

---

## 🎨 Features

### 1. Blueprint Converter
- Upload any image (PNG, JPG, WEBP)
- AI converts it to a futuristic cyan/blue blueprint style
- Edge detection + grid overlay + corner markers
- Download the result

### 2. Voice Assistant
- Click microphone to record
- Auto-detects Hindi or English
- AI responds in the same language
- Text-to-speech playback
- Conversation history

### 3. AI Chatbot
- Full conversation memory (last 6 messages)
- Optional web search toggle
- Text-to-speech for responses
- Clear chat functionality
- Source citations when using search

---

## 🛠️ Tech Stack

**Frontend:**
- Next.js 15 (App Router)
- React 19
- TypeScript
- Tailwind CSS 4
- Radix UI (Tabs)
- Lucide React Icons

**Backend:**
- FastAPI
- Pillow (Image Processing)
- NumPy
- httpx (HTTP client)
- python-multipart

**AI APIs:**
- OpenAI GPT-4o-mini (Chat)
- OpenAI Whisper (Speech-to-Text)
- OpenAI TTS (Text-to-Speech)
- SerpAPI (Web Search - optional)

---

## 📝 Notes

- The app works in **demo mode** without an API key, but AI features will show placeholder responses.
- Set `OPENAI_API_KEY` for full functionality.
- For web search, also set `SERPAPI_KEY`.
- The blueprint conversion is done locally using PIL/Numpy (no external AI needed for this feature).
- Voice recording requires HTTPS or localhost due to browser security restrictions.

---

## 🐛 Troubleshooting

**Frontend can't connect to backend:**
- Make sure backend is running on port 8000
- Check `next.config.js` rewrites configuration

**Microphone not working:**
- Use HTTPS or localhost (browser requirement)
- Allow microphone permissions in browser

**CORS errors:**
- Backend CORS is configured for localhost:3000
- Ensure you're running frontend on port 3000
