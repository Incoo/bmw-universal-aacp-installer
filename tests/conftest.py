import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def downloads(tmp_path_factory, monkeypatch):
    """Never touch the real temp/ folder or settings."""
    from core import settings, version_checker
    monkeypatch.setattr(settings, "settings_file", lambda: tmp_path_factory.getbasetemp() / "none" / "settings.json")
    folder = tmp_path_factory.mktemp("downloads")
    monkeypatch.setattr(version_checker, "downloads_dir", lambda: folder)
    return folder
