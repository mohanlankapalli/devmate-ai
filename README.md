# DevMate AI

**A local, permission-gated AI agent that works like a coding co-worker on your own machine.**

It reads your real files, writes real code, and runs real commands — and asks
for your approval before anything consequential. Every edit shows a diff.
Every command shows the exact command line. Every overwrite keeps a backup.

![demo](assets/demo.gif)

## Why

Cloud coding assistants are convenient, but the interesting work — inspecting
your repo, fixing a config, running a build — happens on *your* machine, with
*your* files. DevMate is a small, readable, single-package Python agent you can
read end to end in an afternoon and trust because you can see every decision
it makes.

It is also a clean reference implementation of how an agent like Kiro or
Claude Code actually works: an agent loop, a tool layer, a permission gate,
and a model behind a swappable interface.

## Install

Full step-by-step: [docs/SETUP.md](docs/SETUP.md).

Quick version — requires Python 3.12+ and a free Gemini API key
([get one here](https://aistudio.google.com/app/apikey)).

```powershell
git clone git@github.com:mohanlankapalli/devmate-ai.git
cd devmate-ai
python -m venv .venv
.venv\Scripts\activate            # or .venv/Scripts/activate on Linux/macOS
pip install -e .
setx GEMINI_API_KEY "<your-key>"  # then open a new terminal
```

On Linux/macOS, `export GEMINI_API_KEY="<your-key>"` instead of `setx`.

## Run

```powershell
devmate                       # interactive REPL
devmate "explain this repo"  # single task, then exit
```

Grant the folders DevMate may read freely:

```
/grant C:\Users\you\projects
```

## The safety model (the point of the project)

| Action                         | What happens                                     |
|--------------------------------|--------------------------------------------------|
| Read inside allowed roots      | runs automatically                                |
| Read anywhere else             | asks once; approval unlocks that folder for the session |
| Write / edit                   | asks, showing the full unified diff              |
| Overwrite / edit existing file | a `.bak` backup is saved first                    |
| Run command                    | asks, showing the exact command line              |
| Secret-looking paths (`.env`, `.ssh`, `*.pem`, `*token*`, ...) | extra loud warning before asking |

Everything the agent does is logged to `~/.devmate/sessions/` as JSONL.

## Commands

    /allowed          show allowed roots
    /grant <path>     allow a root for reads (persisted)
    /revoke <path>    remove an allowed root
    /model [name]     show or change model (default gemini-3.8-flash)
    /session          show session log location
    /help, /exit

## Architecture (one screen)

    CLI (devmate)  ->  Agent loop  ->  Gemini (function calling)
                          |
                     Permission gate  ->  filesystem / shell
                          |
                     Session log (~/.devmate/sessions)

- `devmate/agent.py` — the loop: decide → tool → result → repeat (with a
  runaway guard)
- `devmate/tools.py` — read_file, list_dir, search_files, write_file,
  edit_file, run_command
- `devmate/permissions.py` — every action passes through here
- `devmate/provider.py` — Gemini behind a swappable ModelProvider interface
  (Ollama/local models plug in here)
- `devmate/safety.py` — sensitive-path detection
- `devmate/persona.py` — the system prompt

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full walkthrough.

## Tests

```powershell
python -m pytest tests -q            # unit tests: loop, tools, gate, safety
python tests/e2e_smoke.py            # live Gemini round-trip (needs valid key)
```

## Status

v1 — working agent, tested, in daily use. Roadmap in
[docs/ROADMAP.md](docs/ROADMAP.md): session resume, per-command allowlists,
MongoDB event mirror, Ollama provider.

## License

MIT — see [LICENSE](LICENSE).
