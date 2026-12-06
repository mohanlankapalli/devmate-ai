# DevMate AI

A local, permission-gated AI agent that works like Kiro, on your own machine.
It reads your files, writes your code, and runs your commands — asking
before anything consequential.

## Install

```powershell
cd devmate-ai
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

## Configure

Get a free API key at https://aistudio.google.com/app/apikey, then:

```powershell
setx GEMINI_API_KEY "<your-key>"
```

Open a new terminal afterwards.

## Run

```powershell
devmate                     # interactive
devmate "list files here"   # single task
```

First run: grant the folders DevMate may read freely, e.g. inside the REPL:

```
/grant C:\Users\mohan\GitHub
```

## Commands

    /allowed          show allowed roots
    /grant <path>     allow a root for reads (persisted)
    /revoke <path>    remove an allowed root
    /model [name]     show or change model (default gemini-2.0-flash)
    /session          show session log location
    /help, /exit

## Safety model

- Reads inside allowed roots run automatically.
- Every other read, all writes/edits, and all shell commands require
  y/N approval, with the full diff or command shown first.
- Secret-looking paths (.env, .ssh, *.pem, *token*, ...) get an extra
  warning.
- Every overwrite/edit saves a .bak backup.
- Everything the agent does is logged to ~/.devmate/sessions/.

## Tests

```powershell
python -m pytest tests -q
python tests\e2e_smoke.py     # live Gemini round-trip (needs valid key)
```
