"""What the program remembers between starts. Never a password."""
import json
import os
from pathlib import Path

from core.detector import DEFAULT_HOST

DEFAULTS = {"system": "nbt", "host": DEFAULT_HOST, "right_hand": False, "auto_open": True,
            "width": 0, "height": 0, "x": -1, "y": -1}       # window geometry, 0/-1 means "not saved yet"


def settings_file() -> Path:
    base = Path(os.environ.get("APPDATA") or Path.home() / ".config")
    return base / "BMW-Universal-AACP-Installer" / "settings.json"


def load() -> dict:
    try:
        data = json.loads(settings_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data = data if isinstance(data, dict) else {}
    return {key: data[key] if type(data.get(key)) is type(default) else default for key, default in DEFAULTS.items()}


def save(values: dict) -> None:
    """Only the known settings are written. Failing to remember them must never stop the program."""
    try:
        path = settings_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_text(json.dumps({key: values.get(key, DEFAULTS[key]) for key in DEFAULTS}, indent=2), encoding="utf-8")
        part.replace(path)
    except OSError:
        pass
