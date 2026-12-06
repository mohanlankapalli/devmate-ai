# Usage Guide

## First run

```powershell
devmate
```

You land in the REPL:

```
you >
```

Start by granting the folder you work in:

```
/grant C:\Users\you\projects
```

This is persistent — it is saved in `~/.devmate/config.json`.

## Everyday tasks

Ask in plain language; the agent picks tools as needed:

- "list what's in this folder and summarize the project"
- "read main.py and tell me what the config loader does"
- "find all terraform files and check the resource naming"
- "add a README section about running the tests, then show me the change"

The last one exercises writes: you will see a diff and an approve prompt:

```
[approval needed] edit:
  C:\you\projects\app\README.md
  ---- preview ----------------------------------------
   1 @@ -10,6 +10,9 @@
   ...
  ----------------------------------------------------
  approve? [y/N]
```

Approve with `y`. Decline with anything else (just Enter).

## Reading outside your granted roots

The agent asks, you approve, and that folder is unlocked for the session:

```
[approval needed] read outside allowed roots:
  C:\some\other\folder\config.yaml
  approve? [y/N] y
  [granted read access for this session: C:\some\other\folder]
```

## Running commands

```
[approval needed] run command:
  python -m pytest tests -q
  approve? [y/N] y
```

Approving once lets the exact same command repeat freely this session;
anything different asks again.

## Slash commands

    /allowed            show allowed roots
    /grant <path>       allow a root for reads (persisted)
    /revoke <path>      remove an allowed root
    /model [name]       show or change model
    /session            show session log location
    /help               help
    /exit               quit

## Session logs

Every session writes JSONL to `~/.devmate/sessions/`. Review what the agent
did:

```powershell
Get-Content ~\.devmate\sessions\<id>.jsonl
```

## Troubleshooting

| Symptom                              | Fix                                            |
|--------------------------------------|------------------------------------------------|
| `GEMINI_API_KEY is not set`          | setx it, open a NEW terminal                   |
| `model ... no longer available`      | `/model gemini-3.8-flash` or latest            |
| Activate.ps1 blocked                 | `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| Key rejected (API_KEY_INVALID)       | generate a fresh key in AI Studio              |
