"""
Permission gate.

Kiro-style access model:
- The agent CAN do anything on the machine in principle...
- ...but every consequential action requires explicit user approval:
    - reads outside the allowed roots: ask, offer to remember the root
    - writes / edits: ask, showing the full content or diff
    - shell commands: ask, showing the exact command line
    - sensitive paths (secrets): extra loud warning, ask twice-ish
- Reads inside allowed roots run freely (that is what the roots are for).

The gate is UI-agnostic: it takes an `ask` callable, so the CLI supplies
a console prompt and tests can supply an auto-yes/auto-no.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass
from typing import Callable

from .config import Config, path_in_roots
from .safety import is_sensitive


class Decision(enum.Enum):
    ALLOW = "allow"
    DENY = "deny"


@dataclass
class PermissionRequest:
    """One action the agent wants to perform."""

    action: str          # "read" | "write" | "edit" | "run"
    target: str          # path for file ops, command line for "run"
    detail: str = ""     # preview: content, diff, or notes
    sensitive: bool = False
    reason: str = ""     # why sensitive, when it is


AskFn = Callable[[PermissionRequest], Decision]


class PermissionGate:
    """
    Central choke point for every tool action.

    The tool implementations never touch the filesystem or shell without
    passing through here first.
    """

    def __init__(self, config: Config, ask: AskFn):
        self.config = config
        self.ask = ask
        # Roots approved for this session only (not persisted).
        self.session_roots: list[str] = []
        # Actions approved "always" for this session, keyed by (action, target).
        self.session_always: set[tuple[str, str]] = set()

    # ---------------------------------------------------------------- api

    def check_read(self, path: str) -> bool:
        """Reads inside allowed roots are free; anything else asks."""
        if self.config.is_read_allowed(path) or self._in_session_roots(path):
            sensitive, reason = is_sensitive(path)
            if sensitive:
                req = PermissionRequest(
                    action="read", target=path, sensitive=True, reason=reason
                )
                return self.ask(req) == Decision.ALLOW
            return True

        sensitive, reason = is_sensitive(path)
        req = PermissionRequest(
            action="read", target=path, sensitive=sensitive, reason=reason
        )
        if self.ask(req) == Decision.DENY:
            return False

        # Offer to remember the parent directory as an allowed root.
        from pathlib import Path
        import os

        root = str(Path(os.path.expandvars(path)).expanduser().resolve().parent)
        self.session_roots.append(root)
        print(f"  [granted read access for this session: {root}]")
        return True

    def check_write(self, path: str, preview: str) -> bool:
        req = PermissionRequest(action="write", target=path, detail=preview)
        sensitive, reason = is_sensitive(path)
        if sensitive:
            req.sensitive, req.reason = True, reason
        return self.ask(req) == Decision.ALLOW

    def check_edit(self, path: str, diff: str) -> bool:
        req = PermissionRequest(action="edit", target=path, detail=diff)
        sensitive, reason = is_sensitive(path)
        if sensitive:
            req.sensitive, req.reason = True, reason
        return self.ask(req) == Decision.ALLOW

    def check_run(self, command: str) -> bool:
        if ("run", command) in self.session_always:
            return True
        req = PermissionRequest(action="run", target=command)
        if self.ask(req) == Decision.ALLOW:
            self.session_always.add(("run", command))
            return True
        return False

    # ------------------------------------------------------------ helpers

    def _in_session_roots(self, path: str) -> bool:
        return path_in_roots(path, self.session_roots)
