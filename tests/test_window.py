"""The window opens and a job reaches it."""
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from core import version_checker  # noqa: E402
from core.cancel import Cancel  # noqa: E402
from ui import main_window  # noqa: E402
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


def test_cancel_stops_a_job(window):
    cancel = Cancel()

    def job(log, progress):
        while True:
            progress(1, 2)

    window.start("Working…", job, lambda _: pytest.fail("it was cancelled"), cancel)
    assert window.cancel_btn.isEnabled()
    window.cancel_btn.click()
    window.wait()
    assert "Cancelled." in window.log_view.toPlainText() and not window.cancel_btn.isEnabled()


def test_report_is_saved_without_the_password(window, monkeypatch, tmp_path):
    path = tmp_path / "report.txt"
    monkeypatch.setattr(main_window.QFileDialog, "getSaveFileName", lambda *a: (str(path), ""))
    monkeypatch.setattr(QMessageBox, "information", lambda *a: None)
    window.pass_edit.setText("hunter2")
    window.say("tried hunter2")
    window.on_report()
    text = path.read_text(encoding="utf-8")
    assert "Ready." in text and "hunter2" not in text


def test_choices_are_remembered(window, monkeypatch, tmp_path):
    monkeypatch.setattr(main_window.settings, "settings_file", lambda: tmp_path / "settings.json")
    window.system_combo.setCurrentIndex(window.system_combo.findData("cic"))
    window.cic_page.widget().side_combo.setCurrentIndex(1)
    window.close()
    again = MainWindow()
    assert again.target().key == "cic" and again.cic_page.widget().side_combo.currentIndex() == 1


def test_coding_is_a_stick_and_not_a_head_unit(window):
    assert window.system_combo.findData("cic_coding") < 0 and "cic_coding" in window.version_rows
    cic = window.cic_page.widget()
    assert cic._choice()[0] == "menu" and cic.options.isEnabled()
    cic.coding_radio.setChecked(True)
    assert cic._choice()[0] == "coding" and not cic.options.isEnabled() and "WRITE" in cic.steps.text()


def test_ssh_test_button_reports_result(window, monkeypatch):
    from core.detector import SshStatus
    monkeypatch.setattr(QMessageBox, "information", lambda *a: None)
    monkeypatch.setattr(main_window, "ssh_test",
                        lambda *a: SshStatus(reachable=True, port=22, authenticated=True, ready=True,
                                             message="SSH is open and the password works.", facts=["Host: x"]))
    window.pass_edit.setText("secret")
    window.ssh_btn.click()
    window.wait()
    assert "SSH is open" in window.log_view.toPlainText()
    assert window.facts == ["Host: x"]
    assert "secret" not in "".join(window.lines)
