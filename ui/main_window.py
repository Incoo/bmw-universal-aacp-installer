"""BMW Universal AACP Installer: main window. Install · CIC USB stick · Downloads · About"""
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QPoint, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFontDatabase, QGuiApplication, QIcon, QTextCursor
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QFrame, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QProgressBar,
    QPushButton, QScrollArea, QTabWidget, QTextEdit, QVBoxLayout, QWidget
)

from core import nbt_install, report, settings
from core import version_checker as versions
from core.cancel import Cancel
from core.detector import HeadUnit, detect_head_unit, ssh_test
from core.install_dispatcher import launch, prepare_installer
from core.systems import GUIDE, STICK, SYSTEMS
from core.paths import bundle_dir
from core.updates import newer_version
from core.version import CREDITS, INSTALLER_AUTHOR, INSTALLER_URL, VERSION
from ui.cic_page import CicPage
from ui.theme import STYLESHEET
from ui.worker import Worker

DETECTED = {HeadUnit.NBT: "nbt", HeadUnit.NBT_EVO_ID4: "nbt_evo"}


def scrollable(page: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setWidget(page)
    return scroll


def muted(text: str) -> QLabel:
    label = QLabel(text)
    label.setProperty("muted", True)
    label.setWordWrap(True)
    return label


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"CarPlay & Android Auto Installer for BMW  ·  {VERSION}")
        icon = bundle_dir() / "ui" / "assets" / "icon.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))
        self.setMinimumSize(920, 640)
        self.resize(1000, 780)
        self.setStyleSheet(STYLESHEET)
        self.worker = None
        self.update_worker = None
        self.lines = []             # the activity, with times
        self.facts = []             # what the last Detect looked at
        self.releases = {}          # key: what GitHub had at the last check
        self.remembered = settings.load()
        self._dl = None             # (start time, last time, last bytes, rate) while downloading

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.update_note = QLabel()
        self.update_note.setObjectName("update")
        self.update_note.setTextFormat(Qt.RichText)
        self.update_note.setOpenExternalLinks(True)
        self.update_note.hide()
        root.addWidget(self.update_note)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.install_page = scrollable(self._build_install_tab())
        self.cic_page = scrollable(CicPage(self))
        self.versions_page = self._build_versions_tab()
        self.tabs.addTab(self.install_page, "Install")
        self.tabs.addTab(self.cic_page, "CIC USB Stick")
        self.tabs.addTab(self.versions_page, "Downloads")
        self.tabs.addTab(self._build_about_tab(), "About")
        root.addWidget(self.tabs, 1)

        # Below every tab: what is going on
        footer = QFrame()
        footer.setObjectName("footer")
        box = QVBoxLayout(footer)
        box.setContentsMargins(24, 10, 24, 14)
        bar_row = QHBoxLayout()
        bar_row.setSpacing(12)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        self.progress.setRange(0, 1)
        bar_row.addWidget(self.progress, 1)
        self.progress_label = QLabel()
        self.progress_label.setObjectName("progresstext")
        self.progress_label.setMinimumWidth(260)
        self.progress_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        bar_row.addWidget(self.progress_label)
        box.addLayout(bar_row)
        row = QHBoxLayout()
        row.addWidget(muted("Activity"), 1)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.on_cancel)
        self.cancel_btn.setEnabled(False)
        row.addWidget(self.cancel_btn)
        self.report_btn = QPushButton("Save problem report…")
        self.report_btn.clicked.connect(self.on_report)
        row.addWidget(self.report_btn)
        box.addLayout(row)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setFixedHeight(96)
        mono = QFontDatabase.systemFont(QFontDatabase.FixedFont)
        mono.setPointSize(10)
        self.log_view.setFont(mono)
        box.addWidget(self.log_view)
        root.addWidget(footer)

        self.on_target()
        self.refresh_versions()
        self._restore_geometry()
        self.say("Ready.")

    def _restore_geometry(self):
        w, h = self.remembered["width"], self.remembered["height"]
        if w >= self.minimumWidth() and h >= self.minimumHeight():
            self.resize(w, h)
        x, y = self.remembered["x"], self.remembered["y"]
        if x >= 0 and y >= 0:
            screen = QGuiApplication.screenAt(QPoint(x, y))
            if screen and screen.availableGeometry().contains(QPoint(x + 60, y + 20)):
                self.move(x, y)

    # ------------------------------------------------------------------
    # Background jobs: one at a time
    # ------------------------------------------------------------------
    LEVEL_COLOUR = {"ok": "#53c07a", "warn": "#e0a23c", "error": "#e86b6b", "info": "#d5dce3"}

    @staticmethod
    def _level(text: str) -> str:
        low = text.lower()
        if low.startswith("error") or "failed" in low or low.startswith("cancel"):
            return "error"
        if low.startswith("warning") or "could not" in low or "differ" in low or "missing" in low:
            return "warn"
        if "matches github" in low or "are correct" in low or "ready" in low or "finished" in low or "is here" in low:
            return "ok"
        return "info"

    def say(self, text: str, level: str = None):
        self.lines.append(f"{datetime.now():%H:%M:%S}  {text}")        # the report keeps plain text
        cursor = self.log_view.textCursor()
        cursor.movePosition(QTextCursor.End)
        fmt = cursor.charFormat()
        fmt.setForeground(QColor(self.LEVEL_COLOUR[level or self._level(text)]))
        if self.log_view.toPlainText():
            cursor.insertText("\n")
        cursor.insertText(text, fmt)
        self.log_view.setTextCursor(cursor)
        self.log_view.ensureCursorVisible()

    def start(self, title: str, job, done, cancel: Cancel = None):
        """Run job(log, progress) in the background, then done(result) in the window. With cancel it can be stopped."""
        if self.worker is not None:
            return
        self.say(title)
        self.tabs.setEnabled(False)
        self.cancel_btn.setEnabled(cancel is not None)
        self.progress.setRange(0, 0)
        self._dl = None
        self.progress_label.clear()
        outcome = {}
        self.worker = Worker(job, self, cancel)
        self.worker.log.connect(self.say)
        self.worker.progress.connect(self._on_progress)
        self.worker.done.connect(lambda result: outcome.update(result=result))
        self.worker.failed.connect(lambda text: outcome.update(error=text))
        self.worker.finished.connect(lambda: self._on_finished(outcome, done))
        self.worker.start()

    @staticmethod
    def _mb(n: int) -> str:
        return f"{n / 1024 ** 2:.1f} MB"

    def _on_progress(self, done: int, total: int, note: str = ""):
        now = time.monotonic()
        if self._dl is None or done < self._dl[2]:        # a new file starts counting from zero
            self._dl = (now, now, done, 0.0)
        start, last_time, last_bytes, rate = self._dl
        if now - last_time >= 0.3:
            step = (done - last_bytes) / (now - last_time)
            rate = step if rate == 0 else rate * 0.6 + step * 0.4     # smooth it a little
            self._dl = (start, now, done, rate)
        parts = []
        if note:
            parts.append(note)
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(done)
            parts.append(f"{done * 100 // total}%  \u00b7  {self._mb(done)} / {self._mb(total)}")
        else:
            self.progress.setRange(0, 0)
            parts.append(self._mb(done))
        if rate > 0:
            parts.append(f"{self._mb(int(rate))}/s")
        self.progress_label.setText("   ".join(parts))

    def _on_failed(self, text: str):
        self.say("Error: " + text)
        QMessageBox.warning(self, "That did not work", text)

    def _on_finished(self, outcome: dict, done):
        self.worker.deleteLater()
        self.worker = None
        self.progress.setRange(0, 1)
        self.progress.reset()
        self.progress_label.clear()
        self._dl = None
        self.cancel_btn.setEnabled(False)
        self.tabs.setEnabled(True)
        self.refresh_versions()
        if "result" in outcome:
            done(outcome["result"])
        elif "error" in outcome:
            self._on_failed(outcome["error"])
        else:
            self.say("Cancelled.")

    def on_cancel(self):
        if self.worker is not None and self.worker.cancel:
            self.cancel_btn.setEnabled(False)
            self.say("Cancelling…")
            self.worker.cancel.set()

    def closeEvent(self, event):
        if self.worker is not None:
            self.say("Please wait until this step has finished, or cancel it.")
            event.ignore()
            return
        self.remember()
        if self.update_worker is not None:
            self.hide()
            self.update_worker.wait()       # a few seconds at most, its request has a time limit

    def remember(self):
        cic = self.cic_page.widget()
        settings.save({"system": self.target().key, "host": self.ip_edit.text().strip(),
                       "right_hand": cic.side_combo.currentIndex() == 1, "auto_open": cic.open_combo.currentIndex() == 0,
                       "width": self.width(), "height": self.height(), "x": self.x(), "y": self.y()})

    def check_for_update(self):
        """Quietly, when the program starts. Without internet nothing is shown."""
        def done(found):
            if found:
                self.update_note.setText(f"Version {found['tag']} of this program is available. "
                                         f"<a href='{found['url']}' style='color:#8db8ff;'>Open the download page</a>")
                self.update_note.show()

        def finished():
            self.update_worker = None

        self.update_worker = Worker(lambda log, progress: newer_version(), self)
        self.update_worker.done.connect(done)
        self.update_worker.finished.connect(finished)
        self.update_worker.start()

    def on_report(self):
        name = Path.home() / f"bmw-installer-report-{datetime.now():%Y%m%d-%H%M}.txt"
        path, _ = QFileDialog.getSaveFileName(self, "Save problem report", str(name), "Text (*.txt)")
        if not path:
            return
        try:
            Path(path).write_text(report.build("\n".join(self.lines), self.facts, [self.pass_edit.text()]),
                                  encoding="utf-8")
        except OSError as e:
            self._on_failed(f"The report could not be saved: {e}")
            return
        self.say(f"Report saved: {path}")
        QMessageBox.information(self, "Report saved", "The password is not in it, but the head unit's IP address and "
                                "software versions are. Read it before you attach it to an issue on GitHub.")

    # ------------------------------------------------------------------
    # Install
    # ------------------------------------------------------------------
    def _build_install_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 16, 24, 12)

        group = QGroupBox("Head unit")
        box = QVBoxLayout(group)
        self.system_combo = QComboBox()
        for system in SYSTEMS.values():
            if system.head_unit:
                self.system_combo.addItem(system.label, system.key)
        self.system_combo.setCurrentIndex(max(0, self.system_combo.findData(self.remembered["system"])))
        self.system_combo.currentIndexChanged.connect(self.on_target)
        box.addWidget(self.system_combo)
        self.target_note = muted("")
        box.addWidget(self.target_note)
        self.needs = QLabel()
        self.needs.setTextFormat(Qt.RichText)
        self.needs.setWordWrap(True)
        self.needs.setOpenExternalLinks(True)
        box.addWidget(self.needs)
        layout.addWidget(group)

        group = QGroupBox("Not sure? Detect it over ENET")
        box = QVBoxLayout(group)
        row = QHBoxLayout()
        row.addWidget(QLabel("IP address:"))
        self.ip_edit = QLineEdit(self.remembered["host"])
        row.addWidget(self.ip_edit, 1)
        row.addSpacing(8)
        row.addWidget(QLabel("Root password:"))
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        row.addWidget(self.pass_edit, 1)
        self.ssh_btn = QPushButton("Test SSH")
        self.ssh_btn.setToolTip("Checks that SSH is open and the root password works. Changes nothing.")
        self.ssh_btn.clicked.connect(self.on_ssh_test)
        row.addWidget(self.ssh_btn)
        detect = QPushButton("Detect")
        detect.clicked.connect(self.on_detect)
        self.pass_edit.returnPressed.connect(self.on_detect)
        row.addWidget(detect)
        box.addLayout(row)
        box.addWidget(muted("Both only read from the head unit; they change nothing. A CIC cannot be reached this way."))
        self.ssh_help = QLabel('SSH not open yet? It has to be unlocked on the head unit first \u2014 this program does '
                               'not do that. See your project\u2019s instructions (the "Check first" box above).')
        self.ssh_help.setProperty("muted", True)
        self.ssh_help.setWordWrap(True)
        self.ssh_help.setOpenExternalLinks(True)
        box.addWidget(self.ssh_help)
        layout.addWidget(group)

        row = QHBoxLayout()
        row.addStretch()
        self.later_btn = QPushButton("Download for later")
        self.later_btn.setMinimumHeight(38)
        self.later_btn.setToolTip("Gets the package now, so that you need no internet at the car")
        self.later_btn.clicked.connect(self.on_download_for_later)
        row.addWidget(self.later_btn)
        self.dry_btn = QPushButton("Dry run (check only)")
        self.dry_btn.setMinimumHeight(38)
        self.dry_btn.setToolTip("Walks the whole install over SSH but writes nothing to the head unit")
        self.dry_btn.clicked.connect(lambda: self.on_install_native(dry_run=True))
        self.dry_btn.hide()
        row.addWidget(self.dry_btn)
        self.install_btn = QPushButton()
        self.install_btn.setProperty("primary", True)
        self.install_btn.setMinimumSize(200, 38)
        self.install_btn.clicked.connect(self.on_install)
        row.addWidget(self.install_btn)
        layout.addLayout(row)
        layout.addStretch()
        return page

    def target(self):
        return SYSTEMS[self.system_combo.currentData()]

    def native_ready(self) -> bool:
        return self.target().native and nbt_install.available()

    def on_target(self):
        system = self.target()
        native = self.native_ready()
        if system.method == STICK:
            note, button = "Installs from a USB stick that this program prepares.", "Go to CIC USB Stick"
        elif system.method == GUIDE:
            note = ("The project has no Windows installer. It describes the steps over SSH; "
                    "the package for it is under Downloads.")
            button = "Open instructions"
        elif native:
            note = (f"Installs {system.label} over the ENET cable, using {system.owner}'s bundled installer "
                    f"(version {nbt_install.vendored_version()}). Try Dry run first.")
            button = "Install / Update (in-app)"
        else:
            note = (f"Downloads the official installer by {system.owner}, checks it and starts it. "
                    "Enter the IP address and root password there.")
            button = "Install / Update"
        self.target_note.setText(note)
        self.install_btn.setText(button)
        self.dry_btn.setVisible(native)
        self.later_btn.setVisible(not native)
        self.needs.setText("<b>Check first</b><br>" + "<br>".join("•&nbsp; " + need for need in system.needs)
                           + f"<br><a href='{system.guide_url}' style='color:#8db8ff;'>The project's instructions</a>")

    def on_ssh_test(self):
        host, password = self.ip_edit.text().strip(), self.pass_edit.text()
        cancel = Cancel()

        def done(status):
            self.facts = status.facts
            self.say(status.message)
            if status.ready:
                QMessageBox.information(self, "SSH is open", status.message)
            elif status.reachable and not status.authenticated:
                QMessageBox.warning(self, "Wrong password", status.message
                                    + "\n\nThe head unit was reached and SSH is open, but the root password did not work.")
            else:
                QMessageBox.warning(self, "SSH not reachable", status.message
                                    + "\n\nIf the cable and IP address are right, SSH is probably not unlocked on the "
                                    "head unit yet. See the \"Check first\" box for the project\u2019s instructions.")

        self.start(f"Testing SSH at {host}\u2026",
                   lambda log, progress: ssh_test(host, password, log, cancel), done, cancel)

    def on_detect(self):
        host, password = self.ip_edit.text().strip(), self.pass_edit.text()

        cancel = Cancel()

        def done(found):
            self.facts = found.facts
            self.say(f"Detected: {found.unit.value}")
            key = DETECTED.get(found.unit)
            if key:
                self.system_combo.setCurrentIndex(self.system_combo.findData(key))
                self.version_rows[key]["car"].setText(found.installed or "not found")
                self.say(f"Installed on it: {found.installed or 'no version found'}")
            elif found.unit is HeadUnit.ENTRYNAV2:
                self.system_combo.setCurrentIndex(self.system_combo.findData("entrynav2_cp"))
                self.say("Choose CarPlay or Android Auto in the list.")
            else:
                self.say("None of the supported projects is made for this head unit. Do not install.")

        self.start(f"Looking for a head unit at {host}…",
                   lambda log, progress: detect_head_unit(host, password, log, cancel), done, cancel)

    def on_install(self):
        system = self.target()
        if system.method == STICK:
            self.tabs.setCurrentWidget(self.cic_page)
            return
        if system.method == GUIDE:
            QDesktopServices.openUrl(QUrl(system.guide_url))
            return
        if self.native_ready():
            self.on_install_native(dry_run=False)
            return

        def job(log, progress):
            versions.ensure_downloaded(system.key, progress, log)
            return prepare_installer(system.key)

        def done(program):
            tag = versions.downloaded(system.key)["tag"]
            if QMessageBox.question(
                    self, "Start the installer",
                    f"Start {system.owner}'s installer for {system.label}, version {tag}?\n\n"
                    "Before you install: park the car, switch the ignition on, connect a battery charger if you have "
                    "one, and know who can restore the head unit.\n\n"
                    "The installer is not signed, so Windows may warn you.") != QMessageBox.Yes:
                self.say("Not started.")
                return
            try:
                launch(program)
                self.say(f"Started {program.name}. Continue in its window.")
            except Exception as e:
                self._on_failed(str(e))

        self.start(f"Getting the installer for {system.label}…", job, done, Cancel())

    def on_install_native(self, dry_run: bool):
        system = self.target()
        host, password = self.ip_edit.text().strip(), self.pass_edit.text()
        if not password:
            QMessageBox.warning(self, "Root password needed",
                                "Enter the head unit's root password. Press Test SSH first to check it.")
            return

        def go():
            def job(log, progress):
                nbt_install.run_nbt(host, password, log, dry_run=dry_run)
                return dry_run

            def done(was_dry):
                if was_dry:
                    self.say("Dry run finished. Nothing on the head unit was changed.")
                    QMessageBox.information(self, "Dry run finished",
                                            "The whole install was walked over SSH and nothing was changed.\n\n"
                                            "If there were no errors above, a real install should work.")
                else:
                    self.say("Install staged on the head unit.")
                    self.offer_reboot(host, password)

            self.start(("Dry run for " if dry_run else "Installing ") + system.label + "…", job, done)

        if dry_run:
            go()
            return
        if QMessageBox.question(
                self, "Install on the head unit",
                f"Install {system.label} {nbt_install.vendored_version()} on the head unit at {host}?\n\n"
                "This writes to the head unit. It goes into the slot not in use, so if the new version does not "
                "start, the head unit falls back to the old one.\n\n"
                "Park the car, keep the ignition on, and do not switch it off until this finishes. It cannot be "
                "cancelled once started.") == QMessageBox.Yes:
            go()

    def offer_reboot(self, host: str, password: str):
        if QMessageBox.question(
                self, "Restart the head unit",
                "The install is staged. Restart the head unit now to apply it?\n\n"
                "The screen goes dark for about a minute. Afterwards, leave the ignition on for 2 minutes so the new "
                "version can prove itself.") != QMessageBox.Yes:
            self.say("Not restarted. Restart the head unit yourself to apply the install.")
            return

        def job(log, progress):
            nbt_install.reboot_nbt(host, password, log)
            return None

        self.start("Restarting the head unit…", job, lambda _: self.say("Restart sent."))

    def on_download_for_later(self):
        system = self.target()

        def job(log, progress):
            releases = versions.list_releases(system.key)
            best, entry = versions.recommended(releases), versions.downloaded(system.key)
            if best is None:
                raise versions.DownloadError(f"No release with a file for {system.label} was found.")
            if entry is None or entry["tag"] != best["tag"]:
                log(f"Downloading {best['tag']}…")
                versions.download_release(system.key, best, progress, log)
            versions.verified_file(system.key)
            return best["tag"]

        self.start(f"Getting {system.label} for later…", job, lambda tag: self.say(
            f"{system.label} {tag} is on this PC. You need no internet for it at the car."), Cancel())

    # ------------------------------------------------------------------
    # Downloads
    # ------------------------------------------------------------------
    def _build_versions_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 16, 24, 12)

        row = QHBoxLayout()
        row.addWidget(muted("Downloads come from the projects' GitHub releases and are compared with GitHub's SHA-256."), 1)
        check = QPushButton("Check for new versions")
        check.clicked.connect(self.on_check_versions)
        row.addWidget(check)
        layout.addLayout(row)

        card = QFrame()
        card.setObjectName("card")
        grid = QGridLayout(card)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(14)
        for column, title in enumerate(("Package", "On the car", "On this PC", "Version to download", "")):
            grid.addWidget(muted(title), 0, column)
        self.version_rows = {}
        for line, system in enumerate(SYSTEMS.values(), 1):
            name = QLabel(system.label)
            name.setStyleSheet("font-weight: 600;")
            combo = QComboBox()
            combo.setMinimumWidth(270)
            combo.addItem("not checked yet")
            combo.setEnabled(False)
            button = QPushButton("Download")
            button.setEnabled(False)
            button.clicked.connect(lambda _=False, key=system.key: self.on_download(key))
            cells = {"car": muted("–"), "local": muted("–"), "online": combo, "button": button}
            for column, widget in enumerate((name, *cells.values())):
                grid.addWidget(widget, line, column)
            self.version_rows[system.key] = cells
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        layout.addWidget(card)
        layout.addWidget(muted("\"On the car\" is filled in by Detect, for the NBT and the NBT Evo."))
        row = QHBoxLayout()
        self.old_label = muted("")
        row.addWidget(self.old_label, 1)
        self.clean_btn = QPushButton("Remove old downloads…")
        self.clean_btn.clicked.connect(self.on_clean)
        row.addWidget(self.clean_btn)
        everything = QPushButton("Download everything")
        everything.setToolTip("The recommended version of every package, to have them without internet")
        everything.clicked.connect(self.on_download_all)
        row.addWidget(everything)
        layout.addLayout(row)
        layout.addStretch()
        return page

    def refresh_versions(self):
        for key, cells in self.version_rows.items():
            entry = versions.downloaded(key)
            cells["local"].setText(entry["tag"] if entry else "nothing yet")
        size = sum(size for _, size in versions.old_downloads())
        self.old_label.setText(f"Old downloads: {size / 1024 ** 2:.0f} MB" if size else "No old downloads.")
        self.clean_btn.setEnabled(size > 0)

    def on_clean(self):
        old = versions.old_downloads()
        names = "\n".join(path.name for path, _ in old[:12]) + (f"\nand {len(old) - 12} more" if len(old) > 12 else "")
        if QMessageBox.question(self, "Remove old downloads",
                                f"Delete these? The current downloads stay.\n\n{names}") != QMessageBox.Yes:
            return
        freed, failed = versions.remove_old_downloads()
        self.say(f"Removed old downloads: {freed / 1024 ** 2:.0f} MB." + (
            f" {failed} could not be removed. Is an installer still open?" if failed else ""))
        self.refresh_versions()

    def on_download_all(self):
        def done(problems):
            for problem in problems:
                self.say(problem)
            self.say("Not everything could be downloaded." if problems else
                     "Everything is on this PC. You need no internet at the car.")

        self.start("Getting the recommended version of every package…",
                   lambda log, progress: versions.download_all(progress, log), done, Cancel())

    def on_check_versions(self):
        def done(result):
            for key, info in result.items():
                cells, combo = self.version_rows[key], self.version_rows[key]["online"]
                self.releases[key] = info["releases"]
                combo.clear()
                for release in info["releases"]:
                    combo.addItem(release["tag"] + ("  (pre-release)" if release["prerelease"] else ""))
                best = versions.recommended(info["releases"])
                if best:
                    combo.setCurrentIndex(info["releases"].index(best))
                    entry = versions.downloaded(key)
                    if entry and entry["tag"] != best["tag"]:
                        self.say(f"{SYSTEMS[key].label}: {best['tag']} is available, {entry['tag']} is downloaded.")
                else:
                    combo.addItem("unavailable" if info["error"] else "no release")
                    if info["error"]:
                        self.say(f"{SYSTEMS[key].label}: {info['error']}")
                combo.setEnabled(bool(best))
                cells["button"].setEnabled(bool(best))
            self.say("Version check finished.")

        self.start("Asking GitHub for releases…", lambda log, progress: versions.check_all(), done)

    def on_download(self, key: str):
        release = self.releases[key][self.version_rows[key]["online"].currentIndex()]

        def done(path):
            self.say(f"Saved {path}")

        self.start(f"Downloading {SYSTEMS[key].label} {release['tag']}…",
                   lambda log, progress: versions.download_release(key, release, progress, log), done, Cancel())

    # ------------------------------------------------------------------
    # About
    # ------------------------------------------------------------------
    def _build_about_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(10)
        layout.setContentsMargins(24, 16, 24, 12)

        def link(url: str) -> str:
            return f"<a href='{url}' style='color:#4c8dff;'>{url}</a>"

        bundle = ""
        if nbt_install.available():
            bundle = (f"<p>This build bundles valinet's NBT installer (version {nbt_install.vendored_version()}) to "
                      "install NBT in-app. That code is under the PolyForm Noncommercial License and GPLv3, so "
                      "<b>this build is for noncommercial use</b>. See vendor/nbt-aacp for its licences.</p>")
        lines = [f"<p style='font-size:16px;'><b>CarPlay &amp; Android Auto Installer for BMW {VERSION}</b></p>"
                 f"<p>by {INSTALLER_AUTHOR}<br>{link(INSTALLER_URL)}</p>"
                 "<p>Use at your own risk. These are community projects; a failed installation can leave the head unit "
                 "unusable. Not affiliated with BMW AG, MINI, Apple or Google.</p>"
                 + bundle
                 + "<p><b>The work is theirs</b></p>"]
        for c in CREDITS:
            lines.append(f"<p><b>{c['project']}</b> by {c['author']}<br>{c['description']}"
                         + (f"<br>{link(c['url'])}" if c["url"] else "") + "</p>")
        text = QLabel("".join(lines))
        text.setTextFormat(Qt.RichText)
        text.setWordWrap(True)
        text.setOpenExternalLinks(True)
        layout.addWidget(text)
        layout.addStretch()
        return scrollable(page)
