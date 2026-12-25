# SikshaSathi AI Backend

FastAPI API with configurable OpenAI-compatible chat and study-tool generation (summaries, quizzes, flashcards), clearly labeled demo fallback, PDF text extraction, and session-only document context.

```bash
python -m venv .venv
source .venv/bin/activate # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open `/docs` for interactive API docs. Configure environment variables from root `.env.example`.

To enable live chat, set backend-only `AI_PROVIDER=openai-compatible`, `AI_API_KEY`, `AI_MODEL`, and `AI_BASE_URL`. The provider must expose an OpenAI-style `/chat/completions` endpoint. Keep the key out of the frontend and source control.

PDF extraction supports selectable text and scanned-page OCR via PyMuPDF + pytesseract. Render installs Tesseract from backend/apt.txt. Authenticated original-PDF storage uses a private S3-compatible bucket (AWS S3, Cloudflare R2, or compatible provider); metadata is kept in PostgreSQL per student. Set backend-only S3_BUCKET, S3_ACCESS_KEY, S3_SECRET_KEY, optional S3_ENDPOINT_URL and S3_REGION. OCR/context extraction works without storage credentials, but permanent original-file saving returns 503 until a bucket is configured.

Study tools use `POST /api/v1/study/generate` with `tool` (`summary`, `quiz`, `flashcards`), `material`, `language` (`en` or `ne`), and optional `count` (3–15). Real generation requires the backend AI provider settings; demo mode clearly returns a setup notice instead of fake model output.
