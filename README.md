# SikshaSathi AI (शिक्षा साथी AI)
**Your Intelligent Learning Companion — सिकाइको साथी, सफलताको आधार।**

A bilingual English + Nepali AI study workspace designed for students. This repository now contains the responsive dashboard, FastAPI service, PDF inspection preview, Docker setup, and CI workflow. AI generation, source-grounded RAG, persistent accounts/library, and production deployment are being developed in the next stages—this README clearly separates shipped features from planned ones.

## Current features
- Responsive premium dashboard and English/Nepali UI toggle
- Study-chat interface connected to the backend endpoint
- FastAPI health endpoint, API overview, request validation
- Demo chat that labels itself clearly (not pretending to be live AI)
- PDF upload inspection endpoint with file-size/type validation and page/text extraction counts
- Dockerfiles, Docker Compose and GitHub Actions build/test workflow
- Roadmap and starter environment configuration

## Tech stack
- Frontend: React, TypeScript, Vite, Lucide icons, custom responsive design
- API: Python 3.12, FastAPI, Pydantic Settings
- PDF: pypdf inspection preview
- CI: GitHub Actions
- Local containers: Docker Compose
- Planned: PostgreSQL + pgvector, page-cited RAG, configurable AI provider, secure auth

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

Copy root `.env.example` to `.env`. The frontend defaults to API `http://localhost:8000`. For a container preview, use `docker compose up --build` and open http://localhost:8080.

## API routes
- `GET /health` — service health
- `GET /api/v1` — API overview
- `POST /api/v1/chat` — validated bilingual demo chat (not a live model yet)
- `POST /api/v1/documents/inspect` — upload a PDF and return page/extracted-text counts; no persistent storage/indexing yet

## Roadmap
See [docs/ROADMAP.md](docs/ROADMAP.md). The next major milestone is a secure AI provider integration plus document processing and retrieval that cites uploaded file/page sources. API keys will stay server-side; free usage will have transparent limits because no model provider offers guaranteed unlimited free inference.

## Safety and privacy
- Never commit real API keys or credentials.
- Do not upload sensitive or confidential study files to an unverified deployment.
- Demo replies are explicitly identified; they should not be treated as generated AI answers.
- Source-grounded answers, access controls, data deletion and production privacy guarantees are required before public launch.
