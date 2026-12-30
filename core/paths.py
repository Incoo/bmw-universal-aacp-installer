"""Where the program finds its files and keeps its downloads."""
import os
import sys
from pathlib import Path


def app_dir() -> Path:
    """The folder of the EXE, or the project folder when run from source."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bundle_dir() -> Path:
    """Files packed into the EXE. Read-only: a one-file EXE unpacks them to a folder that is deleted on exit."""
    return Path(getattr(sys, "_MEIPASS", app_dir()))


def downloads_dir() -> Path:
    """temp/ next to the program, or the user's own folder if that place cannot be written (Program Files)."""
    folder = app_dir() / "temp"
    try:
        folder.mkdir(exist_ok=True)
        probe = folder / ".write-test"
        probe.touch()
        probe.unlink()
        return folder
    except OSError:
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".cache")
        folder = base / "BMW-Universal-AACP-Installer" / "temp"
        folder.mkdir(parents=True, exist_ok=True)
        return folder
