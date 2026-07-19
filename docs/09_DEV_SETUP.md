# Development Environment Setup

This document contains every setup step performed for the DevMate AI project.

---

# Project

Name:
DevMate AI

Purpose:
Learn and build an AI application using a modern full-stack architecture.

---

# Development Machine

Operating System
- Windows 11

IDE
- Kiro
- VS Code

Terminal
- WSL

Version Control
- Git

Container Runtime
- Docker Desktop

---

# Installed Software

## Git

Purpose:
Version control.

Verify

```bash
git --version
```

Installed Version

```
git version 2.54.0.windows.1
```

---

## Node.js

Purpose:
Runs the React frontend.

Verify

```bash
node -v
```

Installed Version

```
v24.15.0
```

---

## npm

Purpose:
Package manager for Node.js.

Verify

```bash
npm -v
```

Installed Version

```
11.12.1
```

---

## Python

Purpose:
Runs the FastAPI backend.

Verify

```bash
python --version
```

Installed Version

```
Python 3.13.x

Reason:
Maximum compatibility with FastAPI, Motor, MongoDB, Docker, and AI libraries.
```

---

## pip

Purpose:
Python package manager.

Verify

```bash
pip --version
```

Installed Version

```
pip 26.0.1
```

---

## Docker

Purpose:
Run application containers.

Verify

```bash
docker --version
```

Installed Version

```
Docker version 29.6.1
```

---

# GitHub

Repository

```
devmate-ai
```

Clone

```bash
git clone <repository-url>
```

---

# Authentication

Method

SSH Keys

Verify

```bash
ssh -T git@github.com
```

Expected Output

```
Hi mohanlankapalli!
You've successfully authenticated.
```

Reason

SSH allows secure Git operations without entering credentials every time.

---

# MongoDB Atlas

Provider

AWS

Cluster

ai-labs

Tier

M0 Free

Purpose

Cloud database for storing AI chat history.

Connection Type

Python Driver

Authentication

Username + Password

Connection String

Stored inside

```
.env
```

Never commit the connection string to GitHub.

---

# Google AI Studio

Purpose

Provides the Gemini API.

Status

Account created.

API Key

Will be stored inside

```
.env
```

Never commit API keys.

---

# Project Structure

```
devmate-ai/
├── AI/
├── assets/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── health.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py
│   │   ├── database/
│   │   │   └── __init__.py
│   │   ├── schemas/
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   └── __init__.py
│   │   └── utils/
│   │       └── __init__.py
│   ├── tests/
│   │   └── __init__.py
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── docs/
├── frontend/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── PROJECT_CONTEXT.md
└── README.md
```

---

# Git Workflow

main

Stable branch

feature/*

Development branches

Workflow

Create Branch

↓

Develop

↓

Commit

↓

Push

↓

Pull Request

↓

Merge to main

---

# Current Progress

## Sprint 0 — Planning (Complete)

- Git installed
- Node.js installed
- Python 3.13.x installed (WSL)
- Docker installed
- Google AI Studio account created
- MongoDB Atlas cluster created
- GitHub repository created
- SSH authentication configured
- Project documentation written (docs/00–12)
- AI constitution and policy files written
- .gitignore configured

## Sprint 1 — Backend Foundation (Complete)

- Backend folder structure created (`app/`, `api/`, `core/`, `database/`, `schemas/`, `services/`, `utils/`, `tests/`)
- FastAPI application factory (`app/main.py`)
- Environment configuration via pydantic-settings (`app/core/config.py`)
- `GET /health` endpoint (`app/api/health.py`)
- Swagger UI available at `http://localhost:8000/docs`
- ReDoc available at `http://localhost:8000/redoc`
- `requirements.txt` with pinned dependencies
- `backend/.env.example` and root `.env.example` created
- `Dockerfile` skeleton created (Python 3.13-slim)
- Server verified: uvicorn starts cleanly, application startup complete

## Running the Backend Locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Endpoints:
- Health check:  http://localhost:8000/health
- Swagger UI:    http://localhost:8000/docs
- ReDoc:         http://localhost:8000/redoc

## Next

- Sprint 2: POST /chat with Gemini AI integration
- Sprint 3: GET /history with MongoDB persistence
- Sprint 4: React frontend
- Sprint 5: Docker Compose full stack