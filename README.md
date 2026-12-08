# AI Nexus

AI Nexus is a full-stack prototype for three workflows: image-to-blueprint conversion, chat, and voice interaction. The blueprint filter runs on the Python backend with Pillow and NumPy. Chat, transcription, and speech synthesis use OpenAI when configured, and optional web search uses SerpAPI.

## Architecture

```mermaid
flowchart LR
    A["Next.js interface"] --> B["FastAPI"]
    B --> C["Pillow and NumPy"]
    B --> D["OpenAI APIs"]
    B --> E["SerpAPI"]
```

The Next.js app forwards same-origin `/api/*` requests to FastAPI on port 8000 through [a rewrite](frontend/next.config.js). The frontend uses React, TypeScript, Tailwind CSS, and Radix UI. The backend uses FastAPI and httpx.

## Run locally

Prerequisites include Python 3.10 or later, Node.js 20 or later, and npm.

```bash
git clone https://github.com/adarsh01-cyber/ai-web-app.git
cd ai-web-app
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn backend.main:app --port 8000
```

On PowerShell, use `.\.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env` in place of the activation and copy commands above.

In a second terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000 for the app and http://localhost:8000/docs for interactive API documentation. Keep the backend on port 8000 unless you update the frontend rewrite. Use localhost or HTTPS for microphone access.

## Configuration

| Variable | Used for |
| --- | --- |
| `OPENAI_API_KEY` | Chat, Whisper transcription, and speech synthesis. Leave blank for local blueprint conversion and demo responses. |
| `SERPAPI_KEY` | Optional live search and search context for chat. |

Configure keys in the backend's local environment. Leave unused keys blank and keep `.env` out of version control.

## API

| Method and path | Purpose |
| --- | --- |
| `GET /api/health` | Backend health |
| `POST /api/blueprint` | Convert an image using the local blueprint filter |
| `POST /api/voice` | Transcribe an uploaded audio recording |
| `POST /api/chat` | Generate a reply with optional search context |
| `POST /api/tts` | Synthesize speech |
| `POST /api/search` | Search the web through SerpAPI |

The API entry point is [backend/main.py](backend/main.py). The UI workflows are in [frontend/app/components](frontend/app/components).

## Development checks

From `frontend`, run `npm run lint` and `npm run build`. For a local smoke check, start both services, check `GET /api/health`, then try the blueprint workflow with a non-sensitive sample image. Chat, transcription, and speech synthesis require an OpenAI key for live responses. Search requires a SerpAPI key for live results.

## Project status

This prototype is configured for local development. The chat endpoint accepts recent conversation history from the client. The backend has no persistent chat storage. Before public deployment, add access controls, request limits, production configuration, and automated tests. With OpenAI configured, the relevant chat text or voice audio is sent to the provider. Search queries are sent to SerpAPI when live search is used. No root license file is currently included.
