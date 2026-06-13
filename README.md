# OSED Tutor
 
An AI-powered study tool for the [Offensive Security Exploit Developer (OSED)](https://www.offsec.com/courses/exp-301/) certification. Generates lesson content, sets practical assignments, grades submissions, and tracks spaced-repetition progress — all scoped to the OSED curriculum.
 
---
 
## Overview
 
OSED Tutor turns the OSED syllabus into an interactive study loop:
 
1. **Generate** — select a lesson and stream a detailed explanation from a hosted LLM (Groq / Llama 3.3 70B)
2. **Practice** — receive a practical assignment (assembly snippet, ROP chain, WinDbg commands, Python exploit script, or vulnerability analysis)
3. **Submit** — your answer is graded by a local LLM (Ollama) against expert-defined rubrics; feedback and knowledge gaps are returned immediately
4. **Track** — a spaced-repetition scheduler (SM-2-style) surfaces the lessons that need the most attention
5. **Augment** — ingest class PDFs, pasted HTML writeups, or full reference books to ground lesson generation in your actual course materials
---
 
## Architecture
 
```
osed-tutor/
├── backend/          # FastAPI — Python 3.11
│   └── app/
│       ├── api/          # Route handlers (thin)
│       ├── controllers/  # Business logic
│       ├── services/
│       │   ├── db/       # Async SQLite (aiosqlite)
│       │   ├── llm/      # LLM abstraction — Groq + Ollama backends
│       │   └── ingest/   # PDF chunker, HTML extractor, smart chunker
│       ├── prompts/      # System + user prompt builders
│       └── models/       # Pydantic schemas
└── frontend/         # React 19 + Vite
    └── src/
        ├── api/          # Fetch wrappers
        └── components/   # Dashboard, LessonPanel, ChatPanel, IngestPanel, …
```
 
**LLM split:** lesson generation, chat, and content augmentation use Groq (fast, cloud-hosted). Assignment grading uses Ollama (local — keeps exam answers off third-party servers).
 
**Database:** SQLite with WAL mode. Schema auto-migrates and seeds the full OSED domain/lesson hierarchy on first run. No external database required.
 
---
 
## Prerequisites
 
| Requirement | Version |
|---|---|
| Python | 3.11+ |
| Node.js | 18+ |
| Ollama | Latest |
| Groq API key | Free tier is sufficient |
 
---
 
## Setup
 
### 1. Clone
 
```bash
git clone https://github.com/<your-username>/osed-tutor.git
cd osed-tutor
```
 
### 2. Backend
 
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
 
cp .env.example .env
# Edit .env — set GROQ_API_KEY at minimum
```
 
**`.env` reference:**
 
| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | *(required)* | Your Groq API key — [console.groq.com](https://console.groq.com) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model for lesson generation and chat |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama endpoint for local grading |
| `OLLAMA_MODEL` | `qwen2.5-coder:3b` | Local model for assignment grading |
| `OLLAMA_TIMEOUT` | `300` | Seconds to wait for Ollama response |
| `DATABASE_URL` | `./osed_tutor.db` | SQLite path |
 
Start the backend:
 
```bash
uvicorn app.main:app --reload --port 8000
```
 
### 3. Ollama (local grader)
 
```bash
# Install Ollama: https://ollama.com
ollama pull qwen2.5-coder:3b
```
 
Any model that follows JSON instructions reliably will work. `qwen2.5-coder:3b` is the recommended balance of speed and quality on CPU-only hardware.
 
### 4. Frontend
 
```bash
cd frontend
cp .env.example .env.local
# VITE_API_URL defaults to http://localhost:8000 — no changes needed for local dev
 
npm install
npm run dev
```
 
Open [http://localhost:5173](http://localhost:5173).
 
---
 
## Content Augmentation
 
The Augment panel (top nav) lets you ground lesson generation in your actual OSED materials rather than the LLM's general knowledge.
 
**Class PDF** — upload the official course PDF for a domain. The ingestion pipeline chunks the PDF by heading, matches each chunk to the nearest lesson by title similarity, and regenerates affected lessons with the new context merged in.
 
**HTML Paste** — paste raw HTML from writeups (Corelan, FuzzySecurity, etc.). The extractor strips markup and feeds the clean text into a specific lesson.
 
**Book PDF** — upload a full reference book (e.g. *The Shellcoder's Handbook*). Smart chunking splits the text into overlapping ~3,000-token windows; an LLM router assigns each chunk to the most relevant lesson before augmentation.
 
All three workflows call `_augment_lesson`, which regenerates the lesson with a merged prompt and caches the result. The original content is overwritten — regenerate to reset.
 
---
 
## Spaced Repetition
 
Lesson status follows five states: `todo → inprogress → struggling → mastered`. After each graded submission the scheduler updates `interval_days` and `ease_factor` (SM-2 algorithm) and sets `due_at`. The Dashboard surfaces lessons due today and highlights struggle areas with LLM-generated improvement suggestions.
 
---
 
## API Reference
 
The FastAPI backend exposes interactive docs at [http://localhost:8000/docs](http://localhost:8000/docs) once running.
 
Key endpoints:
 
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/domains` | List all domains |
| `GET` | `/api/domains/{id}/lessons` | List lessons for a domain |
| `GET` | `/api/lessons/{id}/generate` | Stream lesson content (SSE) |
| `POST` | `/api/lessons/{id}/assignment` | Generate a practical assignment |
| `POST` | `/api/lessons/{id}/submit` | Grade a submission |
| `GET` | `/api/lessons/{id}/chat` | Load chat history |
| `POST` | `/api/chat` | Send a chat message (streamed) |
| `POST` | `/api/ingest/class-pdf` | Ingest a class PDF for a domain |
| `POST` | `/api/ingest/html` | Ingest pasted HTML for a lesson |
| `POST` | `/api/ingest/book-pdf` | Ingest a full book PDF (streamed progress) |
| `GET` | `/api/dashboard` | Aggregate progress stats + suggestions |
 
---
 
## Known Limitations
 
- **CPU-only inference is slow.** Ollama grading on `qwen2.5-coder:3b` without a GPU takes 15–60 seconds per submission depending on hardware. Use a smaller model or a machine with a discrete GPU to improve throughput.
- **Single-user only.** There is no authentication layer. Run locally or behind a firewall.
- **SQLite.** Fine for a single user; not suitable for concurrent multi-user deployments without migrating to PostgreSQL.
- **Augmentation overwrites.** `_augment_lesson` replaces lesson content in place. There is no version history — regenerate the lesson to reset to LLM-only content.
- **OSED curriculum only.** Domains and lessons are seeded from the OSED syllabus. Adding a different course requires editing `sqlite.py` directly.
---
 
## Roadmap
 
See [BACKLOG.md](BACKLOG.md) for the full milestone breakdown. Immediate next items:
 
- Assignment submission endpoint and Ollama grading integration
- Spaced repetition state machine wired to submission grades
- Chat history persistence per domain/session
- Student dashboard with struggle-area analysis
---