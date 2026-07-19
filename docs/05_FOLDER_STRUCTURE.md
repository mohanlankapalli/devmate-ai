# Folder Structure

## Repository Root

```
devmate-ai/
├── AI/                          # AI agent rules and policies
│   ├── AGENT_CONSTITUTION.md
│   ├── KIRO_CONSTITUTION.md
│   ├── PROMPT_GUIDELINES.md
│   └── SECURITY_POLICY.md
├── assets/                      # Static assets (images, diagrams)
├── backend/                     # FastAPI backend application
├── docs/                        # Project documentation
├── frontend/                    # React frontend application (Sprint 4)
├── .env.example                 # Root-level env variable reference
├── .gitignore
├── docker-compose.yml           # Multi-service orchestration (Sprint 5)
├── PROJECT_CONTEXT.md
└── README.md
```

---

## Backend Structure

```
backend/
├── app/                         # Root application package
│   ├── __init__.py
│   ├── main.py                  # FastAPI app factory and router registration
│   ├── api/                     # Route handlers (HTTP layer only, no business logic)
│   │   ├── __init__.py
│   │   ├── health.py            # GET /health
│   │   └── chat.py              # POST /chat, GET /history  [Sprint 2]
│   ├── core/                    # Configuration and shared dependencies
│   │   ├── __init__.py
│   │   └── config.py            # Env variable loading via pydantic-settings
│   ├── database/                # MongoDB connection and client
│   │   ├── __init__.py
│   │   └── client.py            # MongoDB Atlas connection  [Sprint 3]
│   ├── schemas/                 # Pydantic request/response models
│   │   ├── __init__.py
│   │   └── chat.py              # ChatRequest, ChatResponse, HistoryItem  [Sprint 2]
│   ├── services/                # Business logic (no HTTP concerns)
│   │   ├── __init__.py
│   │   ├── gemini_service.py    # Gemini API integration  [Sprint 2]
│   │   └── chat_service.py      # MongoDB read/write logic  [Sprint 3]
│   └── utils/                   # Shared utility helpers
│       └── __init__.py
├── tests/                       # Backend test suite
│   └── __init__.py
├── .env.example                 # Backend env variable reference
├── Dockerfile                   # Container build instructions
└── requirements.txt             # Pinned Python dependencies
```

---

## Frontend Structure

```
frontend/                        # Scaffolded in Sprint 4
├── public/
├── src/
│   ├── components/
│   │   ├── ChatInput.jsx
│   │   ├── ChatHistory.jsx
│   │   └── AnswerDisplay.jsx
│   ├── services/
│   │   └── api.js               # All fetch calls to the backend
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── .env
├── package.json
└── vite.config.js
```

---

## Docs Structure

```
docs/
├── 00_PROJECT_OVERVIEW.md
├── 01_ARCHITECTURE.md
├── 02_FEATURES.md
├── 03_API_SPEC.md
├── 04_DB_SCHEMA.md
├── 05_FOLDER_STRUCTURE.md       # This file
├── 06_UI_UX.md
├── 07_TEAM_TASKS.md
├── 08_CODING_STANDARDS.md
├── 09_DEV_SETUP.md
├── 10_DECISIONS.md
├── 11_ROADMAP.md
└── 12_AI_CONTEXT.md
```

---

## Rules

- Files marked `[Sprint N]` are placeholders — the folder and `__init__.py` exist now, implementation is added in that sprint.
- Never place secrets in any Git-tracked file. Use `.env` (gitignored) and reference `.env.example` for variable names.
- `core/config.py` is the only place that reads environment variables. All other modules receive config through dependency injection.
- Route handlers in `api/` must not contain business logic. Delegate to `services/`.
