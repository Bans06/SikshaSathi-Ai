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

PDF upload extracts selectable text into the response for optional chat context. It is not persisted. Scanned PDFs need OCR, and page-cited RAG is a future milestone.

Study tools use `POST /api/v1/study/generate` with `tool` (`summary`, `quiz`, `flashcards`), `material`, `language` (`en` or `ne`), and optional `count` (3–15). Real generation requires the backend AI provider settings; demo mode clearly returns a setup notice instead of fake model output.
