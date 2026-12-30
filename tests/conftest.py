import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def downloads(tmp_path_factory, monkeypatch):
    """Never touch the real temp/ folder."""
    from core import version_checker
    folder = tmp_path_factory.mktemp("downloads")
    monkeypatch.setattr(version_checker, "downloads_dir", lambda: folder)
    return folder
