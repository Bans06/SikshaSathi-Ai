# SikshaSathi AI (शिक्षा साथी AI)

**Your Intelligent Learning Companion — सिकाइको साथी, सफलताको आधार।**

SikshaSathi AI is a bilingual English/Nepali study workspace for students. GyanSathi AI helps explain concepts, work with study documents, and turn notes into revision materials.

## Live application
- Frontend: https://sikshasathi-ai.onrender.com
- API health: https://sikshasathi-ai-api.onrender.com/health
- API overview: https://sikshasathi-ai-api.onrender.com/api/v1

## Features
- Student-friendly responsive dashboard with English and Nepali UI labels.
- GyanSathi AI chat with quick and deep study modes, Markdown, LaTeX and Mermaid diagrams.
- Configurable OpenAI-compatible AI provider; API credentials stay on the backend.
- PDF text extraction with page labels and OCR fallback for scanned pages, including mixed digital/scanned PDFs.
- Optional private original-PDF storage in Dropbox, with short-lived temporary download links and per-student folders.
- Generate structured summaries, multiple-choice quizzes with scoring and explanations, and interactive flip flashcards.
- Neon Auth student accounts and owner-scoped PostgreSQL chat/study history.
- Search, reopen and delete saved conversations; open and delete saved study items.
- Local study timer and quiz-completion counter.
- Provider timeout/quota/error handling and request/file-size validation.
- FastAPI health endpoint, Docker setup, and GitHub Actions CI.

## Technology
- Frontend: React, TypeScript, Vite, Lucide, React Markdown, KaTeX and Mermaid.
- Backend: Python 3.12, FastAPI, Pydantic Settings, HTTPX.
- Data/auth: PostgreSQL (Neon) and Neon Auth.
- Documents: pypdf, PyMuPDF and Tesseract OCR.
- Optional original-file storage: private Dropbox app folder (current provider); storage adapter is isolated for a future Cloudflare R2 migration.
- Deployment: Render; CI: GitHub Actions.

## Enable live AI
Set these variables on the backend Render service (never in frontend variables):

- AI_PROVIDER=openai-compatible
- AI_API_KEY — secret key from your chosen provider
- AI_MODEL — exact model identifier supported by that provider
- AI_BASE_URL — provider's OpenAI-compatible API base URL; for compatible Gemini endpoints use the provider's documented OpenAI-compatible base URL
- Optional: AI_TIMEOUT_SECONDS=45

The app returns a clearly labelled demo response if live provider settings are missing. Free-tier model availability, rate limits and quotas depend on the provider; no hosted AI provider guarantees unlimited free inference.

## Authentication and database
Configure frontend VITE_NEON_AUTH_URL and backend NEON_AUTH_JWKS_URL, NEON_AUTH_ISSUER, and DATABASE_URL. Neon Auth uses the auth branch's origin as the JWT issuer and audience; the backend validates the EdDSA signature, expiry, issuer, audience, and subject. NEON_AUTH_AUDIENCE defaults to NEON_AUTH_ISSUER when omitted. The PostgreSQL database must contain public.siksha_conversations, public.siksha_messages, and public.siksha_study_items tables with the columns used by the API. Keep credentials in the relevant provider's secret environment settings.

## Optional private PDF storage (Dropbox)
To store original uploaded PDFs (not only extracted text), configure these backend Render environment variables:
- `DROPBOX_APP_KEY`
- `DROPBOX_APP_SECRET` (secret)
- `DROPBOX_REFRESH_TOKEN` (secret; use OAuth offline access)
- `DROPBOX_ROOT_FOLDER=/sikshasathi-project/student-pdfs`

Use a Dropbox app with Full Dropbox access and the `files.content.write` and `files.content.read` scopes. The API creates a student-specific subfolder and stores each original PDF there. Authenticated download links are temporary, and the API checks the requested path belongs to the signed-in student's folder before download or deletion. Keep all Dropbox credentials in backend Render environment variables; never commit or expose them in frontend variables. If Dropbox credentials are absent, PDF text extraction and study-history saving can still work, but original PDF storage is unavailable.

## Run locally
Backend:

    cd backend
    python -m venv .venv
    # Windows: .venv\\Scripts\\activate
    # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000

Frontend:

    cd frontend
    npm install
    npm run dev

Set VITE_API_URL=http://localhost:8000 and VITE_NEON_AUTH_URL for local frontend auth. Copy .env.example to .env for backend settings. Docker development is available with docker compose up --build.

## API routes
- GET /health — liveness check.
- GET /api/v1 — API mode and feature overview.
- POST /api/v1/chat — bilingual AI tutoring with optional document context.
- POST /api/v1/study/generate — summaries, structured MCQ quizzes and flashcards.
- POST /api/v1/documents/inspect — PDF text extraction and OCR.
- POST /api/v1/library/pdfs — authenticated private original-PDF upload (Dropbox required).
- GET /api/v1/library/pdfs/signed-url?path=... — authenticated short-lived PDF download URL.
- /api/v1/history/... — authenticated conversation and study-item history endpoints.

## Important limitations
- The free Render backend may sleep after inactivity; the first request can be delayed while it wakes.
- AI generation requires an internet connection and an available provider quota.
- Original PDF storage requires configured Dropbox app credentials; without them, only extracted text can be saved.
- Study timer and quiz count are browser-local and do not synchronize between devices.
- Document-grounded answers do not yet provide verified retrieval citations for every claim.
- There is no separate administrator dashboard, public class/teacher management, or offline AI inference in this release.
- Before broad public launch, add durable rate limiting/usage quotas, privacy/data-retention controls, monitoring, and an independent security review.

## Security
Never commit AI API keys, Neon credentials, or Dropbox app secrets/refresh tokens. Keep provider and storage secrets in backend environment variables only. Uploaded files may contain personal information; use only a private bucket and grant students access only to their own objects.
