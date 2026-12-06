# DevMate AI — Local Setup Guide (Step by Step)

Follow every step in order. Nothing here touches your machine until you
explicitly approve it inside the agent later.

There is **no database to set up** in v1 — sessions are stored as plain
JSONL files under `~/.devmate/sessions/`. The only external thing you need
is a free Google AI Studio API key.

---

## What you need first

| Requirement | Minimum | Check with |
|---|---|---|
| Operating system | Windows 10/11, Linux, or macOS | — |
| Python | 3.12 or newer | `python --version` |
| Git | any recent version | `git --version` |
| Internet | for the Gemini API only | — |

Estimated time: 10 minutes.

---

## Step 1 — Clone the repository

```powershell
cd C:\Users\<you>\GitHub          # or wherever you keep projects
git clone https://github.com/mohanlankapalli/devmate-ai.git
cd devmate-ai
```

Linux/macOS:

```bash
git clone https://github.com/mohanlankapalli/devmate-ai.git
cd devmate-ai
```

---

## Step 2 — Create a virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\activate
```

If PowerShell blocks the activation script with an execution-policy error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.venv\Scripts\activate
```

(Answer Y. This allows local scripts; unsigned internet scripts stay blocked.
Alternatively skip activation and always call `.venv\Scripts\devmate.exe`
directly.)

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should now see `(.venv)` at the start of your prompt.

---

## Step 3 — Install the package

```powershell
pip install -e .
```

This installs DevMate **and** the `devmate` command, with the dependency
`google-genai`.

Verify:

```powershell
pip show devmate-ai
```

---

## Step 4 — Get a Gemini API key (free)

1. Open https://aistudio.google.com/app/apikey
2. Sign in with any Google account.
3. Click **Create API key** → choose or create a project.
4. Copy the key (starts with `AIza`). The free tier is enough for personal
   use; you do not need billing enabled.

### Step 5 — Store the key as an environment variable

**Never put this key in a file inside the repository.** Environment
variable only — that is also how DevMate reads it.

Windows (PowerShell) — permanent, for your user:

```powershell
setx GEMINI_API_KEY "AIza...your-key..."
```

Then **close and reopen your terminal** (setx only affects new sessions),
reactivate the venv if needed, and confirm:

```powershell
$env:GEMINI_API_KEY     # must print the key
```

Temporary (current window only, before setx takes effect):

```powershell
$env:GEMINI_API_KEY = "AIza...your-key..."
```

Linux/macOS — add to your shell profile (`~/.bashrc`, `~/.zshrc`):

```bash
export GEMINI_API_KEY="AIza...your-key..."
source ~/.bashrc
```

Verify:

```bash
echo $GEMINI_API_KEY
```

---

## Step 6 — First run

```powershell
devmate
```

You should see:

```
DevMate AI — your local agent. /help for commands.
you >
```

If you see `GEMINI_API_KEY is not set`, go back to Step 5 (usually: the
terminal was open before setx).

---

## Step 7 — Grant your project folder

DevMate reads freely only inside folders you grant. In the REPL:

```
/grant C:\Users\<you>\GitHub
```

(Linux/macOS: `/grant /home/<you>/projects`.)

This is saved in `~/.devmate/config.json` — you do it once, ever.

Check it worked:

```
/allowed
```

---

## Step 8 — Your first task

Try a read-only warm-up:

```
read README.md and summarize the safety model in three bullets
```

You'll see the agent call `read_file`, then answer. Then try something that
needs approval, so you experience the gate:

```
add a line to a scratch file called notes.md saying "devmate works", then show me the change
```

You'll get a prompt like:

```
[approval needed] write:
  C:\...notes.md
  ---- preview ----
  NEW FILE C:\...notes.md

  devmate works
  --------------------
  approve? [y/N]
```

`y` approves, anything else (or just Enter) declines.

---

## Step 9 — Verify the install (optional but recommended)

```powershell
python -m pytest tests -q
```

Expected: `28 passed`.

Live round-trip against Gemini (uses your key, costs one tiny request):

```powershell
python tests\e2e_smoke.py
```

Expected: `E2E RESULT: PASS`.

---

## Daily use

```powershell
cd devmate-ai
.venv\Scripts\activate
devmate
```

Slash commands: `/help` lists all of them. Model choice:

- `gemini-3.5-flash-lite` — default, fastest (~1-2s/turn)
- `/model gemini-3.5-flash` — smarter, slower (~20s/turn)
- `/model gemini-3.8-flash` — deep reasoning, slowest

## Where things live

| Thing | Location |
|---|---|
| Your key | environment variable only (`GEMINI_API_KEY`) |
| Allowed roots, model | `~/.devmate/config.json` |
| Session logs (what the agent did) | `~/.devmate/sessions/*.jsonl` |
| Backups before every write | `<file>.bak` next to the file |
| The agent itself | the `devmate/` package in the repo |

## Uninstall

Delete the repo folder, remove the venv with it, and
`setx GEMINI_API_KEY ""` (or remove the variable via System Properties →
Environment Variables). DevMate stores nothing else outside `~/.devmate/`.

---

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `GEMINI_API_KEY is not set` | Terminal opened before `setx`; open a new one |
| `API key not valid` | Key revoked or mistyped; create a fresh one in AI Studio |
| `model ... no longer available` | Google retired it; `/model gemini-flash-lite-latest` |
| Activate.ps1 blocked | `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| Very slow replies | You switched to a reasoning model; `/model gemini-3.5-flash-lite` |
| `pip install -e .` fails | Python < 3.12; upgrade, recreate the venv |
