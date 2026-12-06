# DevMate AI

## What this is

A local, permission-gated AI agent that lives on Mohan's Windows 11 PC and
works like Kiro: it can read files, write code, and run commands, and it
asks for approval before anything consequential.

## Architecture

    CLI (devmate)  ->  Agent loop  ->  Gemini (function calling)
                          |
                     Permission gate  ->  filesystem / PowerShell
                          |
                     Session log (~/.devmate/sessions)

Single Python package: `devmate/`.

- `cli.py`        REPL, permission prompts, slash commands
- `agent.py`      the loop (decide -> tool -> result -> repeat)
- `provider.py`   Gemini behind a swappable ModelProvider interface
- `tools.py`      read_file, list_dir, search_files, write_file, edit_file, run_command
- `permissions.py` every action passes through here
- `safety.py`     sensitive-path (secrets) detection
- `config.py`     ~/.devmate/config.json (allowed roots, model)
- `sessions.py`   JSONL session logs
- `persona.py`    the agent's system prompt

## Access model

- Reads inside allowed roots: automatic.
- Reads outside allowed roots: ask; granting remembers the folder for the session.
- All writes, edits, and shell commands: ask, with full preview (diff or command line).
- Sensitive paths (.env, .ssh, *.pem, *token*, ...): extra warning before asking.
- Backups (.bak) before every overwrite/edit.

## Setup

    python -m venv .venv
    .venv\Scripts\activate
    pip install -e .
    setx GEMINI_API_KEY "<key>"        # from https://aistudio.google.com/app/apikey
    devmate

## Coding style

- Modular, descriptive names, no cleverness.
- Secrets only in environment variables.
- Every tool goes through the permission gate — no exceptions.
- Tests in tests/ must stay green.
