"""
DevMate CLI — the terminal front end.

Run:  devmate            (interactive REPL)
      devmate "task"     (single task, then exit)

Slash commands inside the REPL:
  /allowed      show allowed roots
  /grant <path> persistently allow a root for reads
  /revoke <path> remove a root
  /model        show/change model
  /session      show where this session is logged
  /help         list commands
  /exit         quit
"""

from __future__ import annotations

import sys

from .agent import Agent
from .config import Config, gemini_api_key, DEFAULT_MODEL
from .permissions import Decision, PermissionGate, PermissionRequest
from .persona import SYSTEM_PROMPT
from .provider import GeminiProvider, MissingKeyError
from .sessions import SessionLog

BRIGHT = "\033[96m"
DIM = "\033[90m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"

if sys.platform == "win32":
    import ctypes

    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)


# ---------------------------------------------------------------------
# The permission prompt (the "ask" callback wired into the gate)
# ---------------------------------------------------------------------


def cli_ask(req: PermissionRequest) -> Decision:
    print()
    if req.action == "run":
        print(f"{YELLOW}[approval needed] run command:{RESET}")
        print(f"  {BRIGHT}{req.target}{RESET}")
    elif req.action == "read":
        print(f"{YELLOW}[approval needed] read outside allowed roots:{RESET}")
        print(f"  {BRIGHT}{req.target}{RESET}")
    else:
        print(f"{YELLOW}[approval needed] {req.action}:{RESET}")
        print(f"  {BRIGHT}{req.target}{RESET}")
        if req.detail:
            print(DIM + "  ---- preview " + "-" * 40 + RESET)
            preview = req.detail[:4000]
            print("  " + preview.replace("\n", "\n  "))
            print(DIM + "  " + "-" * 52 + RESET)

    if req.sensitive:
        print(f"{RED}  ⚠ This looks like a SECRET ({req.reason}).")
        print(f"  ⚠ Only approve if you really mean it.{RESET}")

    answer = input(f"{YELLOW}  approve? [y/N] {RESET}").strip().lower()
    return Decision.ALLOW if answer in ("y", "yes") else Decision.DENY


# ---------------------------------------------------------------------
# Tool-call display callbacks
# ---------------------------------------------------------------------


def show_tool_call(name: str, args: dict) -> None:
    short = ", ".join(
        f"{k}={str(v)[:60]!r}" for k, v in args.items() if k != "content"
    )
    content_len = len(args.get("content", "") or "")
    if name == "write_file" and content_len:
        short = f"path={args.get('path', '')!r}, content={content_len} chars"
    print(f"{DIM}  -> {name}({short}){RESET}")


def show_tool_result(name: str, result: str) -> None:
    first = result.splitlines()[0] if result else "(empty)"
    print(f"{DIM}  <- {name}: {first[:120]}{RESET}")


# ---------------------------------------------------------------------
# REPL
# ---------------------------------------------------------------------

HELP = """commands:
  /allowed            show allowed roots
  /grant <path>       allow a root for reads (persisted)
  /revoke <path>      remove an allowed root
  /model [name]        show or change model (default gemini-2.0-flash)
  /session            show session log location
  /help               this help
  /exit               quit"""


def build_agent(cfg: Config) -> Agent:
    provider = GeminiProvider(cfg.model)
    gate = PermissionGate(cfg, ask=cli_ask)
    log = SessionLog()
    agent = Agent(provider, gate, log, on_tool_call=show_tool_call, on_tool_result=show_tool_result)
    agent.start(SYSTEM_PROMPT)
    return agent


def repl(cfg: Config) -> None:
    print(f"{BRIGHT}DevMate AI{RESET} — your local agent. /help for commands.")

    try:
        agent = build_agent(cfg)
    except MissingKeyError as e:
        print(f"\n{RED}{e}{RESET}")
        return

    print(f"{DIM}session log: {agent.log.path}{RESET}")

    while True:
        try:
            user_input = input(f"\n{BRIGHT}you > {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue

        if user_input.startswith("/"):
            if _command(user_input, cfg, agent):
                break
            continue

        try:
            answer = agent.run(user_input)
            print(f"\n{BRIGHT}devmate > {RESET}{answer}")
        except KeyboardInterrupt:
            print(f"\n{DIM}(interrupted){RESET}")


def _command(user_input: str, cfg: Config, agent: Agent) -> bool:
    """Handle a slash command. Returns True when the REPL should exit."""
    parts = user_input.split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if cmd == "/exit":
        return True
    if cmd == "/help":
        print(HELP)
    elif cmd == "/allowed":
        for r in cfg.allowed_roots:
            print(f"  {r}")
    elif cmd == "/grant":
        if arg:
            cfg.add_root(arg)
            print(f"allowed reads under {arg}")
        else:
            print("usage: /grant <path>")
    elif cmd == "/revoke":
        if arg:
            cfg.remove_root(arg)
            print(f"revoked {arg}")
        else:
            print("usage: /revoke <path>")
    elif cmd == "/model":
        if arg:
            cfg.model = arg
            cfg.save()
            print(f"model set to {arg} (restarts will use it)")
        else:
            print(f"model: {cfg.model} (default {DEFAULT_MODEL})")
    elif cmd == "/session":
        print(f"  {agent.log.path}")
    else:
        print(f"unknown command {cmd} — /help")
    return False


def main() -> int:
    cfg = Config.load()

    if not gemini_api_key():
        print("GEMINI_API_KEY is not set. Get a free key at")
        print("https://aistudio.google.com/app/apikey then run:")
        print('  setx GEMINI_API_KEY "<your-key>"   and open a new terminal')
        return 1

    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        try:
            agent = build_agent(cfg)
        except MissingKeyError as e:
            print(e)
            return 1
        print(agent.run(task))
        return 0

    repl(cfg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
