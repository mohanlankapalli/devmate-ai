"""
Sensitive-path detection.

Even though the user can approve any read, files that look like credentials
get an extra loud warning before confirmation, so the agent cannot silently
read a PAT or SSH key while the user is clicking through prompts.
"""

from __future__ import annotations

import fnmatch
import os
from pathlib import Path

# File-name patterns that indicate secrets or credentials.
SENSITIVE_NAMES = [
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.pfx",
    "*.p12",
    "id_rsa*",
    "id_ed25519*",
    "id_ecdsa*",
    ".git-credentials",
    ".netrc",
    "credentials",
    "credentials.json",
    "secrets.*",
    "*secret*",
    "*token*",
    "*password*",
    ".npmrc",
    ".pypirc",
    "azureprofile.json",
    "kubeconfig*",
    "*.kubeconfig",
]

# Directory names that typically hold credentials.
SENSITIVE_DIRS = [".aws", ".ssh", ".gnupg", ".docker", ".azure"]


def is_sensitive(path: str | Path) -> tuple[bool, str]:
    """
    Check whether a path looks like it contains secrets.

    Returns:
        (is_sensitive, reason). reason is empty when not sensitive.
    """
    p = Path(os.path.expandvars(str(path))).expanduser()
    name = p.name.lower()

    for part in p.parts:
        low = part.lower()
        if low in SENSITIVE_DIRS:
            return True, f"path is inside the '{part}' directory"

    for pattern in SENSITIVE_NAMES:
        if fnmatch.fnmatch(name, pattern.lower()):
            return True, f"file name matches secret pattern '{pattern}'"

    return False, ""
