"""
Tool implementations + Gemini function declarations.

Every tool funnels through the PermissionGate before touching the
filesystem or the shell. The model never executes anything itself; it
only emits a tool call that the agent loop passes here.

Tool results are plain strings, truncated to keep them small enough for
the model context (30,000 chars).
"""

from __future__ import annotations

import difflib
import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable

from .permissions import PermissionGate

MAX_OUTPUT = 30_000
MAX_FILE_BYTES = 2_000_000
DEFAULT_TIMEOUT = 120

# ---------------------------------------------------------------------
# Gemini function declarations (the schema shown to the model)
# ---------------------------------------------------------------------


def declarations() -> list[dict]:
    """OpenAPI-style tool schemas handed to the Gemini model."""
    return [
        {
            "name": "read_file",
            "description": (
                "Read a text file. Returns the file content. Use offset/limit "
                "for long files. Binary files are rejected."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Absolute or workspace-relative path"},
                    "offset": {"type": "integer", "description": "0-based line to start from"},
                    "limit": {"type": "integer", "description": "Number of lines to return (default 2000)"},
                },
                "required": ["path"],
            },
        },
        {
            "name": "list_dir",
            "description": (
                "List the contents of a directory: subdirectories and files, "
                "with sizes. Skips node_modules/.git internals."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path"},
                },
                "required": ["path"],
            },
        },
        {
            "name": "search_files",
            "description": (
                "Find files whose names match a glob pattern (e.g. '*.py', "
                "'*.tf') under a directory. Returns up to 200 matches."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob such as *.py"},
                    "path": {"type": "string", "description": "Directory to search under"},
                },
                "required": ["pattern", "path"],
            },
        },
        {
            "name": "write_file",
            "description": (
                "Create or overwrite a file with the given content. The user "
                "must approve. A .bak backup is kept when overwriting."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Target file path"},
                    "content": {"type": "string", "description": "Full file content"},
                },
                "required": ["path", "content"],
            },
        },
        {
            "name": "edit_file",
            "description": (
                "Replace an exact text snippet inside a file. The user must "
                "approve and sees a unified diff first."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File to edit"},
                    "old_text": {"type": "string", "description": "Exact text to replace (must appear once)"},
                    "new_text": {"type": "string", "description": "Replacement text"},
                    "replace_all": {"type": "boolean", "description": "Replace every occurrence"},
                },
                "required": ["path", "old_text", "new_text"],
            },
        },
        {
            "name": "run_command",
            "description": (
                "Run a shell command (PowerShell on this machine). The user "
                "must approve the exact command line. Returns stdout/stderr "
                "and the exit code."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The command to run"},
                    "timeout": {"type": "integer", "description": "Seconds before the command is killed (default 120)"},
                },
                "required": ["command"],
            },
        },
    ]


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------


def _resolve(path: str) -> Path:
    return Path(os.path.expandvars(path)).expanduser().resolve()


def _truncate(text: str) -> str:
    if len(text) > MAX_OUTPUT:
        return text[:MAX_OUTPUT] + f"\n...[truncated, {len(text) - MAX_OUTPUT} chars omitted]"
    return text


# ---------------------------------------------------------------------
# Tool implementations (each returns a string result for the model)
# ---------------------------------------------------------------------


def read_file(gate: PermissionGate, path: str, offset: int = 0, limit: int = 2000) -> str:
    p = _resolve(path)
    if not gate.check_read(str(p)):
        return "Permission denied by user: read of " + str(p)

    if not p.is_file():
        return f"Error: not a file: {p}"
    if p.stat().st_size > MAX_FILE_BYTES:
        return f"Error: file too large to read ({p.stat().st_size} bytes)"

    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "Error: binary or non-UTF-8 file, cannot read."

    lines = text.splitlines()
    selected = lines[offset : offset + limit]
    body = "\n".join(selected)
    return _truncate(f"[{p} | lines {offset}-{offset + len(selected)} of {len(lines)}]\n{body}")


def list_dir(gate: PermissionGate, path: str) -> str:
    p = _resolve(path)
    if not gate.check_read(str(p)):
        return "Permission denied by user: list of " + str(p)

    if not p.is_dir():
        return f"Error: not a directory: {p}"

    out = []
    for entry in sorted(p.iterdir(), key=lambda e: (e.is_file(), e.name.lower())):
        if entry.name in {".git", "node_modules", "__pycache__", ".venv"} and entry.is_dir():
            continue
        size = "DIR " if entry.is_dir() else f"{entry.stat().st_size:>10}"
        out.append(f"{size}  {entry.name}")
        if len(out) >= 500:
            out.append("...[truncated at 500 entries]")
            break
    return _truncate(f"[{p}]\n" + "\n".join(out))


def search_files(gate: PermissionGate, pattern: str, path: str) -> str:
    root = _resolve(path)
    if not gate.check_read(str(root)):
        return "Permission denied by user: search under " + str(root)

    if not root.is_dir():
        return f"Error: not a directory: {root}"

    matches: list[str] = []
    skip = {"node_modules", ".git", "__pycache__", ".venv", "dist", "build"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for fn in filenames:
            import fnmatch

            if fnmatch.fnmatch(fn, pattern):
                matches.append(os.path.join(dirpath, fn))
                if len(matches) >= 200:
                    matches.append("...[truncated at 200 matches]")
                    return _truncate("\n".join(matches))
    if not matches:
        return f"No files matching {pattern!r} under {root}"
    return _truncate("\n".join(matches))


def write_file(gate: PermissionGate, path: str, content: str) -> str:
    p = _resolve(path)

    # Build a preview: existing content diff or "new file".
    if p.exists():
        old = p.read_text(encoding="utf-8", errors="replace")
        diff = "\n".join(
            difflib.unified_diff(
                old.splitlines(), content.splitlines(),
                fromfile=str(p) + " (current)", tofile=str(p) + " (new)",
                lineterm="",
            )
        )
        preview = f"OVERWRITE {p}\n\n{diff or '(no textual change)'}"
    else:
        preview = f"NEW FILE {p}\n\n{content}"

    if not gate.check_write(str(p), preview):
        return "Permission denied by user: write to " + str(p)

    p.parent.mkdir(parents=True, exist_ok=True)
    had_existing = p.exists()
    if had_existing:
        shutil.copy2(p, str(p) + ".bak")  # safety net before overwrite
    p.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} chars to {p}" + (" (backup saved as .bak)" if had_existing else "")


def edit_file(gate: PermissionGate, path: str, old_text: str, new_text: str, replace_all: bool = False) -> str:
    p = _resolve(path)
    if not p.is_file():
        return f"Error: file not found: {p}"

    text = p.read_text(encoding="utf-8")
    count = text.count(old_text)
    if count == 0:
        return "Error: old_text not found in file. Nothing changed."
    if count > 1 and not replace_all:
        return f"Error: old_text appears {count} times. Add replace_all=true or use more context."

    new_content = text.replace(old_text, new_text) if replace_all else text.replace(old_text, new_text, 1)
    diff = "\n".join(
        difflib.unified_diff(
            text.splitlines(), new_content.splitlines(),
            fromfile=str(p), tofile=str(p) + " (edited)",
            lineterm="",
        )
    )

    if not gate.check_edit(str(p), diff):
        return "Permission denied by user: edit of " + str(p)

    shutil.copy2(p, str(p) + ".bak")
    p.write_text(new_content, encoding="utf-8")
    return f"Edited {p}: {count if replace_all else 1} replacement(s) made."


def run_command(gate: PermissionGate, command: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    if not gate.check_run(command):
        return "Permission denied by user: command not run: " + command

    try:
        proc = subprocess.run(
            command,
            shell=True,          # PowerShell/cmd via the user's shell
            capture_output=True,
            text=True,
            timeout=min(timeout, 600),
        )
    except subprocess.TimeoutExpired:
        return f"Error: command timed out after {timeout}s: {command}"

    result = (
        f"exit code: {proc.returncode}\n"
        f"--- stdout ---\n{proc.stdout or '(empty)'}\n"
        f"--- stderr ---\n{proc.stderr or '(empty)'}"
    )
    return _truncate(result)


# ---------------------------------------------------------------------
# Dispatch: name + args from the model -> implementation
# ---------------------------------------------------------------------

IMPLEMENTATIONS: dict[str, Callable[..., str]] = {
    "read_file": read_file,
    "list_dir": list_dir,
    "search_files": search_files,
    "write_file": write_file,
    "edit_file": edit_file,
    "run_command": run_command,
}


def execute(gate: PermissionGate, name: str, args: dict) -> str:
    """Run one tool call after validating the name and arguments."""
    fn = IMPLEMENTATIONS.get(name)
    if fn is None:
        return f"Error: unknown tool {name!r}"
    try:
        return fn(gate, **args)
    except TypeError as e:
        return f"Error: bad arguments for {name}: {e}"
    except Exception as e:  # never crash the agent loop on a tool error
        return f"Error in {name}: {type(e).__name__}: {e}"
