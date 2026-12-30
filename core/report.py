"""The problem report: a text file to attach to an issue."""
import platform
import sys
from datetime import datetime
from pathlib import Path

from core import version_checker as versions
from core.systems import SYSTEMS
from core.version import VERSION


def build(log: str, facts: list[str], secrets: list[str]) -> str:
    """The report's text. secrets (the password) and the user's folder name are taken out."""
    lines = [
        "BMW Universal AACP Installer: problem report",
        f"Made:     {datetime.now():%Y-%m-%d %H:%M}",
        f"Version:  {VERSION} ({'EXE' if getattr(sys, 'frozen', False) else 'from source'})",
        f"System:   {platform.platform()}, Python {platform.python_version()}",
        "", "Downloaded",
    ]
    for key, system in SYSTEMS.items():
        entry = versions.downloaded(key)
        lines.append(f"  {system.label}: {entry['tag'] if entry else '-'}")
    lines += ["", "Head unit (last Detect)", *(f"  {fact}" for fact in facts or ["not detected"]), "", "Activity", log]
    text = "\n".join(lines) + "\n"
    for secret in secrets:
        if secret:
            text = text.replace(secret, "(removed)")
    return text.replace(str(Path.home()), "~")
