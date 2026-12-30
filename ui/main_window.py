"""
BMW Universal AACP Installer — main window.
Clean tabbed interface: Install · CIC USB · Versions · About
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QTextEdit, QLineEdit,
    QMessageBox, QStackedWidget, QFormLayout, QTabWidget,
    QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont
from datetime import datetime

from ui.theme import STYLESHEET
from ui.cic_usb_window import CicUsbWindow
from core.detector import detect_head_unit, HeadUnit
from core.install_dispatcher import (
    check_nbt_evo, install_nbt_evo, check_nbt, install_nbt, InstallError
)
from core.version_checker import (
    check_all, BUNDLED, download_asset,
    load_stored_versions, save_stored_version,
)
from core.version import VERSION, CREDITS, INSTALLER_AUTHOR, INSTALLER_URL
from pathlib import Path
import sys


class VersionCheckWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)

    def run(self):
        try:
            self.finished.emit(check_all())
        except Exception as e:
            self.error.emit(str(e))


class DownloadWorker(QThread):
    finished = Signal(bool, str)
    progress = Signal(int, int)

    def __init__(self, url: str, dest: Path):
        super().__init__()
        self.url = url
        self.dest = dest

    def run(self):
        ok = download_asset(self.url, self.dest, progress=self.progress.emit)
        self.finished.emit(ok, str(self.dest) if ok else \"Download failed\")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f\"BMW Universal AACP Installer  ·  {VERSION}\")
        self.setMinimumSize(920, 640)
        self.setStyleSheet(STYLESHEET)

        self.version_worker = None
        self.download_worker = None
        self._release_data = {}
        self.stored = load_stored_versions()

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header bar
        header = QFrame()
        header.setFixedHeight(52)
        header.setStyleSheet(\"background: #12151a; border-bottom: 1px solid #2e333c;\")
        hlayout = QHBoxLayout(header)
        hlayout.setContentsMargins(20, 0, 20, 0)

        title = QLabel(\"BMW Universal AACP Installer\")
        title.setStyleSheet(\"font-size: 15px; font-weight: 600; color: #ffffff;\")
        hlayout.addWidget(title)

        hlayout.addStretch()

        self.clock = QLabel()
        self.clock.setStyleSheet(\"color: #9aa0a6; font-size: 12px;\")
        hlayout.addWidget(self.clock)

        self._tick()
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(1000)

        root.addWidget(header)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.addTab(self._build_install_tab(), \"Install\")
        self.tabs.addTab(self._build_cic_tab(), \"CIC USB Stick\")
        self.tabs.addTab(self._build_versions_tab(), \"Payload Versions\")
        self.tabs.addTab(self._build_about_tab(), \"About\")
        root.addWidget(self.tabs, 1)

    def _tick(self):
        self.clock.setText(datetime.now().strftime(\"%H:%M\"))

    # ------------------------------------------------------------------
    # Install
    # ------------------------------------------------------------------
    def _build_install_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 20, 24, 20)

        intro = QLabel(\"Select a head unit, connect via ENET, then install or update.\")
        intro.setStyleSheet(\"color: #9aa0a6;\")
        layout.addWidget(intro)

        # Head unit
        sys_group = QGroupBox(\"Head Unit\")
        sys_layout = QHBoxLayout(sys_group)
        self.system_combo = QComboBox()
        self.system_combo.addItems([
            \"Auto-detect\",
            \"CIC_HIGH\",
            \"NBT\",
            \"NBT Evo ID4\",
            \"EntryNav2 CarPlay\",
            \"EntryNav2 Android Auto\",
        ])
        sys_layout.addWidget(QLabel(\"Target:\"))
        sys_layout.addWidget(self.system_combo, 1)
        detect_btn = QPushButton(\"Detect\")
        detect_btn.clicked.connect(self.on_detect)
        sys_layout.addWidget(detect_btn)
        layout.addWidget(sys_group)

        # Connection
        conn_group = QGroupBox(\"ENET Connection\")
        conn_layout = QHBoxLayout(conn_group)
        conn_layout.addWidget(QLabel(\"IP:\"))
        self.ip_edit = QLineEdit(\"169.254.199.99\")
        conn_layout.addWidget(self.ip_edit)
        conn_layout.addWidget(QLabel(\"Password:\"))
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.setPlaceholderText(\"optional\")
        conn_layout.addWidget(self.pass_edit)
        layout.addWidget(conn_group)

        # Action
        actions = QHBoxLayout()
        actions.addStretch()
        self.install_btn = QPushButton(\"Install / Update\")
        self.install_btn.setProperty(\"primary\", True)
        self.install_btn.setMinimumHeight(38)
        self.install_btn.setMinimumWidth(160)
        self.install_btn.clicked.connect(self.on_install)
        actions.addWidget(self.install_btn)
        layout.addLayout(actions)

        # Log
        log_group = QGroupBox(\"Log\")
        log_layout = QVBoxLayout(log_group)
        self.install_log = QTextEdit()
        self.install_log.setReadOnly(True)
        self.install_log.setFont(QFont(\"Cascadia Mono\", 9))
        self.install_log.setMinimumHeight(180)
        log_layout.addWidget(self.install_log)
        layout.addWidget(log_group, 1)

        self.log_message(\"Ready. Select a head unit or press Detect.\")
        return w

    # ------------------------------------------------------------------
    # CIC USB
    # ------------------------------------------------------------------
    def _build_cic_tab(self) -> QWidget:
        cic = CicUsbWindow()
        cic.setWindowFlags(Qt.Widget)
        cic.setWindowModality(Qt.NonModal)
        return cic

    # ------------------------------------------------------------------
    # Payload Versions
    # ------------------------------------------------------------------
    def _build_versions_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        note = QLabel(
            \"Compare the version installed on the head unit, the version bundled in this installer, \"
            \"and the latest available online. Download replaces the bundled payload.\"
        )
        note.setWordWrap(True)
        note.setStyleSheet(\"color: #9aa0a6;\")
        layout.addWidget(note)

        self.ver_labels = {}
        self.ver_combos = {}
        self.ver_download_btns = {}

        systems = [
            (\"nbt\", \"NBT\"),
            (\"nbt_evo\", \"NBT Evo ID4\"),
            (\"cic\", \"CIC\"),
            (\"entrynav2_cp\", \"EntryNav2 CarPlay\"),
            (\"entrynav2_aa\", \"EntryNav2 Android Auto\"),
        ]
        for key, label in systems:
            group = QGroupBox(label)
            form = QFormLayout(group)
            form.setSpacing(8)

            installed_lbl = QLabel(\"— (connect to check)\")
            installed_lbl.setStyleSheet(\"color: #9aa0a6;\")
            in_installer_lbl = QLabel(self.stored.get(key, BUNDLED.get(key, \"?\")))
            online_lbl = QLabel(\"—\")
            online_lbl.setStyleSheet(\"color: #9aa0a6;\")

            form.addRow(\"Installed on head unit:\", installed_lbl)
            form.addRow(\"In this installer:\", in_installer_lbl)
            form.addRow(\"Latest online:\", online_lbl)

            row = QHBoxLayout()
            combo = QComboBox()
            combo.setMinimumWidth(220)
            combo.addItem(\"check first\")
            combo.setEnabled(False)
            self.ver_combos[key] = combo
            row.addWidget(combo, 1)
            dl_btn = QPushButton(\"Download\")
            dl_btn.setEnabled(False)
            dl_btn.clicked.connect(lambda checked=False, k=key: self.on_download(k))
            self.ver_download_btns[key] = dl_btn
            row.addWidget(dl_btn)
            form.addRow(\"Select version:\", row)

            self.ver_labels[key] = {
                \"installed\":: installed_lbl,
                \"in_installer\":: in_installer_lbl,
                \"online\":: online_lbl,
            }
            layout.addWidget(group)

        layout.addStretch()

        bottom = QHBoxLayout()
        bottom.addStretch()
        check_btn = QPushButton(\"Check online versions\")
        check_btn.clicked.connect(self.on_check_versions)
        bottom.addWidget(check_btn)
        layout.addLayout(bottom)

        return w

    # ------------------------------------------------------------------
    # About
    # ------------------------------------------------------------------
    def _build_about_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        title = QLabel(f\"BMW Universal AACP Installer  {VERSION}\")
        title.setStyleSheet(\"font-size: 16px; font-weight: 600;\")
        layout.addWidget(title)

        meta = QLabel(f\"by {INSTALLER_AUTHOR}  ·  {INSTALLER_URL}\")
        meta.setStyleSheet(\"color: #9aa0a6;\")
        meta.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(meta)

        layout.addSpacing(8)

        credits_group = QGroupBox(\"Upstream projects\")
        clayout = QVBoxLayout(credits_group)
        for c in CREDITS:
            line = QLabel(f\"<b>{c['project']}</b> — {c['author']}\")
            line.setTextFormat(Qt.RichText)
            clayout.addWidget(line)
            desc = QLabel(c[\"description\"])
            desc.setStyleSheet(\"color: #9aa0a6; margin-bottom: 6px;\")
            desc.setWordWrap(True)
            clayout.addWidget(desc)
            if c.get(\"url\"):
                url = QLabel(f\"<a href='{c['url']}' style='color:#4c8dff;'>{c['url']}</a>\")
                url.setOpenExternalLinks(True)
                url.setTextInteractionFlags(Qt.TextBrowserInteraction)
                clayout.addWidget(url)
            clayout.addSpacing(4)
        layout.addWidget(credits_group)

        layout.addStretch()
        return w

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def log_message(self, text: str):
        self.install_log.append(text)
        self.install_log.verticalScrollBar().setValue(
            self.install_log.verticalScrollBar().maximum()
        )

    def on_detect(self):
        self.log_message(\"Detecting head unit…\")
        try:
            unit = detect_head_unit(self.ip_edit.text().strip(), self.pass_edit.text())
            if unit:
                self.log_message(f\"Detected: {unit.value}\")
                idx = self.system_combo.findText(unit.value)
                if idx >= 0:
                    self.system_combo.setCurrentIndex(idx)
            else:
                self.log_message(\"Could not detect head unit.\")
        except Exception as e:
            self.log_message(f\"Detect failed: {e}\")

    def on_install(self):
        target = self.system_combo.currentText()
        ip = self.ip_edit.text().strip()
        password = self.pass_edit.text()
        self.log_message(f\"Starting install for {target} at {ip}…\")
        try:
            if target == \"NBT Evo ID4\":
                install_nbt_evo(ip, password)
            elif target == \"NBT\":
                install_nbt(ip, password)
            else:
                self.log_message(f\"Install path for {target} is not yet wired in this build.\")
                return
            self.log_message(\"Install finished.\")
        except InstallError as e:
            self.log_message(f\"Install error: {e}\")
        except Exception as e:
            self.log_message(f\"Unexpected error: {e}\")

    def on_check_versions(self):
        if self.version_worker and self.version_worker.isRunning():
            return
        self.log_message(\"Checking GitHub releases…\")
        self.version_worker = VersionCheckWorker()
        self.version_worker.finished.connect(self._on_versions_ready)
        self.version_worker.error.connect(lambda e: self.log_message(f\"Version check failed: {e}\"))
        self.version_worker.start()

    def _on_versions_ready(self, data: dict):
        self._release_data = data
        for key, info in data.items():
            if key not in self.ver_labels:
                continue
            online = info.get(\"latest\", \"—\")
            self.ver_labels[key][\"online\"].setText(str(online))
            combo = self.ver_combos[key]
            combo.clear()
            releases = info.get(\"releases\", [])
            for r in releases:
                combo.addItem(r.get(\"tag\", r.get(\"name\", \"?\")))
            combo.setEnabled(bool(releases))
            self.ver_download_btns[key].setEnabled(bool(releases))
        self.log_message(\"Version check complete.\")

    def on_download(self, key: str):
        combo = self.ver_combos.get(key)
        if not combo or combo.currentIndex() < 0:
            return
        tag = combo.currentText()
        info = self._release_data.get(key, {})
        releases = info.get(\"releases\", [])
        asset_url = None
        for r in releases:
            if r.get(\"tag\") == tag or r.get(\"name\") == tag:
                asset_url = r.get(\"asset_url\") or r.get(\"url\")
                break
        if not asset_url:
            self.log_message(f\"No download URL for {key} {tag}\")
            return

        # Save next to the executable / script
        if getattr(sys, \"frozen\", False):
            base = Path(sys.executable).parent
        else:
            base = Path(__file__).parent.parent
        dest_dir = base / \"temp\"
        dest_dir.mkdir(exist_ok=True)
        dest = dest_dir / f\"{key}-{tag}.zip\"

        self.log_message(f\"Downloading {key} {tag} → {dest}\")
        self.download_worker = DownloadWorker(asset_url, dest)
        self.download_worker.finished.connect(
            lambda ok, path, k=key, t=tag: self._on_download_done(ok, path, k, t)
        )
        self.download_worker.start()

    def _on_download_done(self, ok: bool, path: str, key: str, tag: str):
        if ok:
            save_stored_version(key, tag)
            self.stored[key] = tag
            if key in self.ver_labels:
                self.ver_labels[key][\"in_installer\"].setText(tag)
            self.log_message(f\"Downloaded and stored {key} {tag}\")
        else:
            self.log_message(f\"Download failed: {path}\")
