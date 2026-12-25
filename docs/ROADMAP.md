# SikshaSathi AI — Product Roadmap

## Product target
A bilingual (Nepali + English) AI learning workspace for students: source-aware study chat, PDF library, summaries, quizzes, flashcards, exam practice, progress tracking, and safe student accounts.

## Delivery stages
- [x] Project repository and product identity
- [x] Responsive bilingual dashboard UI
- [x] FastAPI API scaffold, health checks, validated chat endpoint
- [x] PDF inspection endpoint (limited extraction preview; no persistent upload yet)
- [x] Docker development setup and GitHub Actions checks
- [x] Configurable OpenAI-compatible AI provider for chat and study-tool generation (backend key only; budget controls still needed)
- [ ] Document persistence, PDF text extraction, page-aware chunking
- [ ] Retrieval augmented generation with citations and relevance threshold
- [ ] PostgreSQL schema, migrations, accounts and study workspaces
- [x] AI-generated summaries, quizzes and flashcards from supplied study material (initial workflow; stronger document grounding and citations still needed)
- [ ] Progress tracking, saved conversations, library management
- [ ] Security hardening, rate limits, privacy controls and tests
- [ ] Live deployment, demo dataset, accessible product documentation

## Quality principles
- Do not present demo responses as real AI output.
- Cite uploaded material by page when answering from it; say when the source does not contain an answer.
- Clearly distinguish AI-generated content from user documents.
- Support English and Nepali in product UI and generated learning material.
- Never commit secrets or expose model credentials in frontend bundles.
- Apply reasonable request/file limits and explain free-tier limits transparently.
