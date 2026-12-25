# SikshaSathi AI Backend

FastAPI service with health/API info, input validation, demo chat endpoint, and PDF inspection preview.

```bash
python -m venv .venv
source .venv/bin/activate # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Open `/docs` for interactive API docs. Configure environment variables from root `.env.example`.
