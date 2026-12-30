"""The window opens and a job reaches it."""
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from core import version_checker  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402


@pytest.fixture
def window(monkeypatch):
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: None)
    w = MainWindow()
    w.wait = lambda: [app.processEvents() for _ in iter(lambda: w.worker is not None, False)]
    yield w
    w.wait()


def test_every_target_has_a_next_step(window):
    for i in range(window.system_combo.count()):
        window.system_combo.setCurrentIndex(i)
        assert window.install_btn.text() and window.target_note.text()


def test_version_check_fills_the_table(window, monkeypatch):
    release = {"tag": "v9", "url": "", "prerelease": True, "assets": []}
    result = {key: {"releases": [], "error": "offline"} for key in window.version_rows}
    result["nbt"] = {"releases": [release], "error": None}
    monkeypatch.setattr(version_checker, "check_all", lambda: result)
    window.on_check_versions()
    window.wait()
    assert window.version_rows["nbt"]["online"].currentText().startswith("v9")
    assert window.version_rows["nbt"]["button"].isEnabled()
    assert not window.version_rows["cic"]["button"].isEnabled()


def test_a_failed_job_is_shown_and_the_window_goes_on(window):
    def job(log, progress):
        raise ValueError("no luck")
    window.start("Trying…", job, lambda _: None)
    window.wait()
    assert "no luck" in window.log_view.toPlainText()
    assert window.tabs.isEnabled()
