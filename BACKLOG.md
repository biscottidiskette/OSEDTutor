# OSED Tutor — Backlog

## Status legend
- [ ] todo
- [~] in progress
- [x] done

---

## Milestone 0 — Scaffold
- [x] Repo init + .gitignore
- [x] Backend venv + FastAPI install
- [x] Frontend Vite + React scaffold
- [x] BACKLOG.md + README stub

## Milestone 1 — Health check (first feat: commit)
- [x] GET /api/health endpoint
- [x] Frontend pings health on load and shows status

## Milestone 2 — Domain management
- [x] DB schema: domains, lessons, lesson_status
- [x] GET /api/domains — list all domains
- [x] POST /api/domains — create domain
- [x] Left nav renders domain list from API

## Milestone 3 — Lesson generation (Groq)
- [x] Abstract LLM service interface
- [x] Groq implementation
- [x] POST /api/domains/{id}/lessons/generate
- [x] Lesson content displayed in main panel (streamed)
- [x] Lesson cache (SQLite, overwritable)

## Milestone 4 — Assignment + spaced repetition
- [ ] Assignment submission endpoint
- [ ] Ollama grading implementation
- [ ] Spaced repetition state machine (ToDo → InProgress → Struggling → Mastered)
- [ ] Confidence rating (1–5) submitted alongside answer
- [ ] Lesson status updated in DB

## Milestone 5 — Chat panel
- [ ] POST /api/chat — domain-scoped Q&A
- [ ] Streamed response to frontend
- [ ] Chat history persisted to DB (per domain, per session)
- [ ] Chat history loaded on domain re-visit

## Milestone 6 — Content augmentation
- [ ] PDF upload endpoint (class PDF, chunked by domain heading)
- [ ] HTML paste endpoint (Corelan/FuzzySecurity etc)
- [ ] Book PDF upload with smart chunking
- [ ] Lesson regeneration with augmented context
- [ ] Cache overwrite on regeneration

## Milestone 7 — Student dashboard
- [ ] Aggregate lesson stats per domain
- [ ] Struggle areas calculation from grade history
- [ ] Improvement suggestions (LLM-generated)
- [ ] Lessons completed / in progress / struggling counts

## Milestone 8 — Polish
- [ ] Lesson versioning (keep old before overwrite)
- [ ] Model switching UI (Groq model selector)
- [ ] Export progress report
- [ ] README.md — full distribution-ready docs covering: system requirements (CPU/RAM), Ubuntu setup steps, Python + Node versions, Ollama install + model pull, Groq API key setup, .env.example reference, backend + frontend startup commands, architecture overview, content augmentation guide (PDF/HTML/book workflows), spaced repetition algorithm explanation, and known limitations (CPU-only inference speed)

## Icebox / Future
- [ ] Swap SQLite → PostgreSQL
- [ ] Multi-user support + auth
- [ ] Mobile responsive layout
- [ ] Offline mode (full local LLM)
- [ ] OSED practice exam simulator