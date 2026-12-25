# SikshaSathi AI (शिक्षा साथी AI)
**Your Intelligent Learning Companion — सिकाइको साथी, सफलताको आधार।**

A bilingual English + Nepali AI study workspace designed for students. This repository includes a responsive dashboard, FastAPI service, configurable OpenAI-compatible chat, PDF text extraction and student authentication, PostgreSQL-backed chat and study history, PDF text extraction with saved extracted study text, Docker setup, and CI workflow. Live chat, PDF context, AI summary/quiz/flashcard generation (provider required), searchable chat history, responsive chat UI, Mermaid diagram rendering, and demo-mode safeguards are implemented.

## Current features
- Responsive student-friendly dashboard and English/Nepali UI toggle
- Chat endpoint with a configurable OpenAI-compatible provider (server-side key) and clearly labeled demo fallback
- AI tutoring system prompt designed for clear student explanations and English/Nepali replies
- PDF upload with type/size checks, text extraction, optional chat context, and authenticated saving of extracted PDF text to study history (original PDF binary storage requires Supabase bucket credentials)
- AI study tool endpoint and interactive dashboard panels for summaries, MCQ quizzes and flashcards (live provider required; demo mode clearly labeled)
- Neon Auth student accounts and owner-scoped PostgreSQL chat/study history
- Search and delete saved conversations; reopen prior chat sessions
- Responsive student dashboard/chat, math/science deep mode, Markdown/LaTeX rendering, Mermaid diagram display
- Provider timeout, invalid-key, quota/rate-limit and malformed-response handling
- FastAPI health endpoint, API overview and request validation
- Dockerfiles, Docker Compose and GitHub Actions build/test workflow

## Tech stack
- Frontend: React, TypeScript, Vite, Lucide icons, custom responsive design
- API: Python 3.12, FastAPI, Pydantic Settings, HTTPX
- PDF: pypdf
- CI: GitHub Actions
- Local containers: Docker Compose
- Planned: page-cited retrieval, original PDF binary storage, learning analytics/progress tracking, interactive quiz grading and production abuse protection

## Run locally
### API
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Vite dashboard: http://localhost:5173

Copy root `.env.example` to `.env`. Frontend defaults to API `http://localhost:8000`. For a container preview, use `docker compose up --build` and open http://localhost:8080.

## Enable live AI
Set these backend environment variables (never put the secret in frontend/Vite variables):
- `AI_PROVIDER=openai-compatible` (any provider exposing OpenAI-style chat completions)
- `AI_API_KEY=your_server_side_secret`
- `AI_MODEL=the_model_name_from_your_provider`
- `AI_BASE_URL=https://api.openai.com/v1` (or your provider's compatible API base)
- Optional: `AI_TIMEOUT_SECONDS=45`

The default is demo mode. No provider is included with unlimited free inference; API pricing, quotas and model availability depend on your chosen provider.

## API routes
- `GET /health` — service health
- `GET /api/v1` — API overview and current AI mode
- `POST /api/v1/chat` — bilingual demo or live AI chat; accepts optional extracted `document_text`
- `POST /api/v1/documents/inspect` — upload PDF, extract selectable text and return it for temporary chat context (not saved server-side)
- `POST /api/v1/study/generate` — generate bilingual summaries, quizzes or flashcards from provided study material

## Roadmap
See [docs/ROADMAP.md](docs/ROADMAP.md). Next milestones: persistent study library, safer document chunking with accurate citations, auth, progress tracking, security hardening and deployment.

## Safety and privacy
- Never commit real API keys or credentials.
- The provider key is used only by the backend; do not expose it in frontend config.
- Uploaded PDF text can be saved to a student's authenticated study history in PostgreSQL; original PDF files are not stored unless private Supabase Storage is configured.
- Do not upload sensitive or confidential study files to an unverified deployment.
- Scanned PDFs require OCR, which is not yet included in the live deployment.
- Answers based on document context do not yet include verified page-level citations.
- Production privacy, access controls, abuse protection, quotas and data deletion are required before public launch.
