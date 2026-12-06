# Security Model

DevMate can, in principle, do anything on the machine it runs on. That power
is bounded by four layers, in the order a real action hits them:

## 1. The permission gate (permissions.py)

- Reads inside explicitly allowed roots (`/grant`) run automatically.
- Reads anywhere else require approval; one approval unlocks the folder for
  the session only (not persisted).
- Writes, edits, and shell commands always require approval. The prompt
  shows the full diff or the exact command line — never a vague description.
- Approvals are per action. Only an exact previously-approved command repeats
  without asking within one session.

## 2. Secret-aware warnings (safety.py)

File names and directories matching credential patterns — `.env`, `.ssh`,
`.aws`, `*.pem`, `*token*`, `id_rsa*`, `kubeconfig*`, and others — trigger a
red extra warning before the approval prompt, so a secret can't slip through
a routine y/N.

## 3. Reversibility

- Every overwrite and edit saves a `.bak` copy of the original first.
- `edit_file` refuses ambiguous edits (the snippet must match exactly once
  unless `replace_all` is explicit).
- Command runs are capped at 10 minutes, output truncated.

## 4. No secrets in the agent's world

- The API key is read from an environment variable, never written or logged.
- The system prompt instructs the model never to repeat secret values it
  happens to see.

## Residual risk (be honest with yourself)

- `run_command` with approval is arbitrary code execution. The gate shows you
  the command; reading it is your job. Pipelines like
  `curl ... | powershell -` deserve extra scrutiny.
- The model chooses *which* tool to call; a prompt-injected file content
  could steer it. The gate still sits between it and the machine, so the
  worst case is it asks you something cleverly phrased — but approve
  thoughtfully.
- Session logs record tool results (truncated) and may contain file content
  you had the agent read. They live in `~/.devmate/sessions/`.
