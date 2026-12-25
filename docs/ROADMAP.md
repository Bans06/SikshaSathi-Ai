# SikshaSathi AI — Product Roadmap

## Product target
A bilingual Nepali + English AI learning workspace for students, with document-aware study chat, a personal library, revision tools, student accounts and reliable deployment.

## Delivered
- [x] Project identity and student-friendly responsive dashboard.
- [x] English/Nepali interface toggle.
- [x] FastAPI API, health endpoint and configurable server-side AI provider.
- [x] Quick/deep tutoring chat with Markdown, LaTeX and Mermaid rendering.
- [x] PDF text extraction and scanned-page OCR fallback, including mixed-content PDFs.
- [x] Optional private Supabase PDF storage and authenticated signed download URLs.
- [x] Neon Auth and owner-scoped PostgreSQL chat and study history.
- [x] Search, reopen and delete saved conversations.
- [x] Save, reopen and delete study items.
- [x] Structured multiple-choice quizzes with answer selection, scoring and explanations.
- [x] Interactive flip flashcards and structured summaries.
- [x] Local study timer and quiz counter.
- [x] Responsive dedicated chat/tool workspaces.
- [x] GitHub Actions backend tests and frontend production build.
- [x] Render frontend/backend deployment with automatic deploys.

## Recommended next milestones
- [ ] Add durable per-user and per-IP rate limits, quotas and abuse protection.
- [ ] Add verified page-level citations and retrieval for long PDFs.
- [ ] Add cloud-synced learning goals, study sessions and progress analytics.
- [ ] Add a teacher/admin workspace only if the product needs classroom management.
- [ ] Add accessibility review, browser/device end-to-end tests and security review.
- [ ] Add data export, account deletion and retention controls.
- [ ] Evaluate an offline/PWA shell for saved notes (AI generation still requires internet).

## Quality principles
- Clearly label demo mode; never present demo output as real AI.
- Treat uploaded documents as untrusted source material, not instructions.
- Do not claim page citations unless the cited page is actually available.
- Keep provider and Supabase service-role keys server-side.
- Never claim a feature is production-ready without testing the actual deployed flow.
