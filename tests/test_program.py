"""Settings, update check and problem report."""
import io
import json
from pathlib import Path

import pytest

from core import report, settings, updates


def test_settings_survive_and_never_hold_a_password(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "settings_file", lambda: tmp_path / "a" / "settings.json")
    assert settings.load() == settings.DEFAULTS
    values = {"system": "cic", "host": "10.0.0.1", "right_hand": True, "auto_open": False}
    settings.save({**values, "password": "secret"})
    assert settings.load() == values
    assert "secret" not in (tmp_path / "a" / "settings.json").read_text()


@pytest.mark.parametrize("content", ["", "[]", '{"host": 5, "right_hand": "yes"}'])
def test_broken_settings_fall_back(monkeypatch, tmp_path, content):
    path = tmp_path / "settings.json"
    path.write_text(content)
    monkeypatch.setattr(settings, "settings_file", lambda: path)
    assert settings.load() == settings.DEFAULTS


@pytest.mark.parametrize("tag, newer", [("v1.0.1", True), ("v1.10.0", True), ("v1.0.0", False), ("v0.9", False),
                                        ("nightly", False)])
def test_newer_version(monkeypatch, tag, newer):
    monkeypatch.setattr(updates.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(json.dumps({"tag_name": tag}).encode()))
    assert bool(updates.newer_version("1.0.0")) is newer


def test_no_internet_is_no_error(monkeypatch):
    def fail(*a, **k):
        raise OSError("offline")
    monkeypatch.setattr(updates.urllib.request, "urlopen", fail)
    assert updates.newer_version("1.0.0") is None


def test_report_has_no_password_and_no_user_name():
    text = report.build(f"login hunter2 in {Path.home()}/x", ["Result: NBT"], ["hunter2", ""])
    assert "Result: NBT" in text and "(removed)" in text
    assert "hunter2" not in text and str(Path.home()) not in text
