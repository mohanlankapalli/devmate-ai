"""
Configuration.

Persistent user settings live in ~/.devmate/config.json:
    {
      "allowed_roots": ["C:\\Users\\mohan\\GitHub"],
      "model": "gemini-2.0-flash"
    }

API keys are NEVER stored in the config file. The Gemini key is read from
the GEMINI_API_KEY environment variable only.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_DIR = Path.home() / ".devmate"
CONFIG_FILE = CONFIG_DIR / "config.json"
SESSIONS_DIR = CONFIG_DIR / "sessions"

DEFAULT_MODEL = "gemini-3.5-flash-lite"


@dataclass
class Config:
    """User-level configuration for the agent."""

    allowed_roots: list[str] = field(default_factory=list)
    model: str = DEFAULT_MODEL

    # ------------------------------------------------------------------ load

    @staticmethod
    def load() -> "Config":
        """Load config from disk, creating defaults on first run."""
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                return Config(
                    allowed_roots=data.get("allowed_roots", []),
                    model=data.get("model", DEFAULT_MODEL),
                )
            except (json.JSONDecodeError, OSError):
                pass
        cfg = Config()
        cfg.save()
        return cfg

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps(
                {"allowed_roots": self.allowed_roots, "model": self.model},
                indent=2,
            ),
            encoding="utf-8",
        )

    # ------------------------------------------------------------ allowed

    def add_root(self, root: str) -> None:
        """Persistently allow a root directory for read access."""
        root = str(Path(root).resolve())
        if root not in self.allowed_roots:
            self.allowed_roots.append(root)
            self.save()

    def remove_root(self, root: str) -> None:
        root = str(Path(root).resolve())
        if root in self.allowed_roots:
            self.allowed_roots.remove(root)
            self.save()

    def is_read_allowed(self, path: str | Path) -> bool:
        """True when a path is inside one of the allowed roots (reads auto-approved)."""
        return path_in_roots(path, self.allowed_roots)


def path_in_roots(path: str | Path, roots: list[str]) -> bool:
    """True when `path` resolves inside one of `roots`."""
    p = Path(os.path.expandvars(str(path))).expanduser().resolve()
    for root in roots:
        try:
            p.relative_to(Path(root).resolve())
            return True
        except ValueError:
            continue
    return False


def gemini_api_key() -> str:
    """Read the Gemini API key from the environment. Never from disk."""
    return os.environ.get("GEMINI_API_KEY", "")
