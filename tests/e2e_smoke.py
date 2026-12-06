"""Manual e2e smoke test: real Gemini call, harmless read-only task.

Usage (from repo root):
    .venv/Scripts/python tests/e2e_smoke.py

Reads GEMINI_API_KEY from the environment, or falls back to backend/.env
WITHOUT printing it.
"""

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if not os.environ.get("GEMINI_API_KEY"):
    env_file = ROOT / "backend" / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("GEMINI_API_KEY="):
                os.environ["GEMINI_API_KEY"] = line.split("=", 1)[1].strip().strip('"')

sys.path.insert(0, str(ROOT))

from devmate.agent import Agent
from devmate.config import Config
from devmate.permissions import Decision, PermissionGate
from devmate.persona import SYSTEM_PROMPT
from devmate.provider import GeminiProvider
from devmate.sessions import SessionLog

workspace = Path(tempfile.mkdtemp(prefix="devmate-e2e-"))
(workspace / "hello.txt").write_text("The secret word is BLUEWHALE.", encoding="utf-8")

cfg = Config()
cfg.allowed_roots = [str(workspace)]

calls = []


def ask(req):
    calls.append(req)
    print(f"[gate] would ask: {req.action} {req.target[:80]}")
    return Decision.ALLOW


gate = PermissionGate(cfg, ask=ask)
from devmate.config import DEFAULT_MODEL
agent = Agent(GeminiProvider(DEFAULT_MODEL), gate, SessionLog(session_id="e2e"))
agent.start(SYSTEM_PROMPT)

answer = agent.run(
    f"Use the read_file tool to read hello.txt inside {workspace}, "
    "then tell me the secret word it contains."
)
print("\n--- agent answer ---")
print(answer)

ok = "BLUEWHALE" in answer.upper()
print("\nE2E RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)

