"""
Main window of the Universal Installer.
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QTextEdit, QLineEdit,
    QMessageBox, QStackedWidget, QFileDialog
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ui.cic_usb_window import CicUsbWindow
from ui.about_dialog import AboutDialog
from core.detector import detect_head_unit, HeadUnit
from core.install_dispatcher import (
    check_nbt_evo, install_nbt_evo, check_nbt, install_nbt, InstallError
)
from core.version_checker import check_all, BUNDLED, download_asset
from core.version import VERSION
from pathlib import Path


class VersionCheckWorker(QThread):
    """Runs GitHub version checks off the UI thread."""
    finished = Signal(dict)
    error = Signal(str)

    def run(self):
        try:
            status = check_all()
            self.finished.emit(status)
        except Exception as e:
            self.error.emit(str(e))


class DownloadWorker(QThread):
    """Downloads a selected release asset."""
    finished = Signal(bool, str)
    progress = Signal(int, int)

    def __init__(self, url: str, dest: Path):
        super().__init__()
        self.url = url
        self.dest = dest

    def run(self):
        ok = download_asset(self.url, self.dest, progress=self.progress.emit)
        self.finished.emit(ok, str(self.dest) if ok else "Download failed")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"BMW Universal AACP Installer  {VERSION}")
        self.setMinimumSize(720, 520)
        self.cic_window = None

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 16, 20, 16)

        # Header
        header = QLabel("Universal Installer")
        header.setFont(QFont("Segoe UI", 18, QFont.Bold))
        layout.addWidget(header)
        sub = QLabel("CIC_HIGH  ·  NBT  ·  NBT Evo ID4")
        sub.setStyleSheet("color: #666;")
        layout.addWidget(sub)

        # System selection
        sys_group = QGroupBox("Head Unit")
        sys_layout = QHBoxLayout(sys_group)
        self.system_combo = QComboBox()
        self.system_combo.addItems([
            "Auto-detect",
            "CIC_HIGH",
            "NBT",
            "NBT Evo ID4",
        ])
        sys_layout.addWidget(QLabel("Select:"))
        sys_layout.addWidget(self.system_combo, 1)
        detect_btn = QPushButton("Detect")
        detect_btn.clicked.connect(self.on_detect)
        sys_layout.addWidget(detect_btn)
        layout.addWidget(sys_group)

        # Connection (ENET)
        conn_group = QGroupBox("ENET Connection (NBT / NBT Evo)")
        conn_layout = QHBoxLayout(conn_group)
        conn_layout.addWidget(QLabel("IP:"))
        self.ip_edit = QLineEdit("169.254.199.99")
        conn_layout.addWidget(self.ip_edit)
        conn_layout.addWidget(QLabel("Password:"))
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        conn_layout.addWidget(self.pass_edit)
        layout.addWidget(conn_group)

        # Versions
        ver_group = QGroupBox("Payload Versions")
        ver_layout = QVBoxLayout(ver_group)
        self.ver_labels = {}
        self.ver_combos = {}
        self.ver_download_btns = {}
        self._release_data = {}  # key -> list of release dicts

        for key, label in [("nbt", "NBT"), ("nbt_evo", "NBT Evo ID4"), ("cic", "CIC")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(f"{label}:"))
            combo = QComboBox()
            combo.setMinimumWidth(180)
            combo.addItem(f"bundled {BUNDLED.get(key, '?')}")
            combo.setEnabled(False)
            self.ver_combos[key] = combo
            row.addWidget(combo, 1)
            lbl = QLabel(—)
            lbl.setStyleSheet("color: #444;")
            lbl.setMinimumWidth(140)
            self.ver_labels[key] = lbl
            row.addWidget(lbl)
            dl_btn = QPushButton("Download")
            dl_btn.setEnabled(False)
            dl_btn.clicked.connect(lambda checked=False, k=key: self.on_download(k))
            self.ver_download_btns[key] = dl_btn
            row.addWidget(dl_btn)
            ver_layout.addLayout(row)

        check_ver_btn = QPushButton("Check for updates")
        check_ver_btn.clicked.connect(self.on_check_versions)
        self.check_ver_btn = check_ver_btn
        ver_layout.addWidget(check_ver_btn)
        layout.addWidget(ver_group)

        # Actions
        actions = QHBoxLayout()
        self.install_btn = QPushButton("Install / Update")
        self.install_btn.setMinimumHeight(36)
        self.install_btn.clicked.connect(self.on_install)
        actions.addWidget(self.install_btn)

        self.usb_btn = QPushButton("Prepare CIC USB Stick…")
        self.usb_btn.setMinimumHeight(36)
        self.usb_btn.clicked.connect(self.open_cic_usb)
        actions.addWidget(self.usb_btn)

        about_btn = QPushButton("About")
        about_btn.setMinimumHeight(36)
        about_btn.clicked.connect(self.open_about)
        actions.addWidget(about_btn)
        layout.addLayout(actions)

        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 9))
        self.log.setMinimumHeight(160)
        layout.addWidget(self.log)

        self.log_message("Ready. Select a head unit or press Detect.")
        self.version_worker = None
        self.download_worker = None

    def log_message(self, text: str):
        self.log.append(text)

    def current_system(self) -> str:
        return self.system_combo.currentText()

    def on_detect(self):
        self.log_message("Detecting…")
        hu = detect_head_unit(self.ip_edit.text())
        self.log_message(f"Detection result: {hu.value}")
        if hu != HeadUnit.UNKNOWN:
            self.system_combo.setCurrentText(hu.value)

    def on_install(self):
        system = self.current_system()
        if system == "Auto-detect":
            QMessageBox.information(self, "Select system", "Please select a head unit or run Detect first.")
            return
        host = self.ip_edit.text().strip()
        password = self.pass_edit.text()
        if system != "CIC_HIGH" and not password:
            QMessageBox.warning(self, "Password", "Enter the head unit root password.")
            return

        self.log_message(f"Install / Update requested for {system}")
        if system == "CIC_HIGH":
            self.log_message("CIC_HIGH uses USB stick. Use 'Prepare CIC USB Stick…'")
            self.open_cic_usb()
            return

        try:
            if system == "NBT Evo ID4":
                self.log_message("Running NBT Evo check…")
                check_nbt_evo(host, password, self.log_message)
                reply = QMessageBox.question(
                    self, "Confirm install",
                    "Check passed. Install / update on NBT Evo ID4?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.Yes:
                    self.log_message("Installing…")
                    install_nbt_evo(host, password, self.log_message)
                    self.log_message("Install finished.")
            elif system == "NBT":
                self.log_message("Running NBT check…")
                check_nbt(host, password, self.log_message)
                reply = QMessageBox.question(
                    self, "Confirm install",
                    "NBT install path is a placeholder. Continue?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.Yes:
                    install_nbt(host, password, self.log_message)
        except InstallError as e:
            self.log_message(f"Error: {e}")
            QMessageBox.warning(self, "Install error", str(e))
        except Exception as e:
            self.log_message(f"Unexpected: {e}")
            QMessageBox.critical(self, "Error", str(e))

    def on_check_versions(self):
        if self.version_worker and self.version_worker.isRunning():
            return
        self.log_message("Checking GitHub releases…")
        self.check_ver_btn.setEnabled(False)
        self.check_ver_btn.setText("Checking…")

        self.version_worker = VersionCheckWorker()
        self.version_worker.finished.connect(self.on_versions_ready)
        self.version_worker.error.connect(self.on_versions_error)
        self.version_worker.start()

    def on_versions_ready(self, status: dict):
        self.check_ver_btn.setEnabled(True)
        self.check_ver_btn.setText("Check for updates")
        for key, info in status.items():
            lbl = self.ver_labels.get(key)
            combo = self.ver_combos.get(key)
            dl_btn = self.ver_download_btns.get(key)
            if not lbl or not combo:
                continue

            releases = info.get("releases") or []
            self._release_data[key] = releases

            combo.blockSignals(True)
            combo.clear()
            if releases:
                for r in releases:
                    tag = r["tag_name"].lstrip("v")
                    combo.addItem(tag, userData=r)
                combo.setEnabled(True)
                if dl_btn:
                    dl_btn.setEnabled(True)
            else:
                combo.addItem("unavailable")
                combo.setEnabled(False)
                if dl_btn:
                    dl_btn.setEnabled(False)
            combo.blockSignals(False)

            if info["latest"] == "unavailable":
                lbl.setText("unavailable")
                lbl.setStyleSheet("color: #888;")
            elif info["up_to_date"]:
                lbl.setText("up to date")
                lbl.setStyleSheet("color: #2a7;")
            else:
                lbl.setText(f"newer: {info['latest']}")
                lbl.setStyleSheet("color: #c60;")
            self.log_message(f"{info['name']}: bundled {info['bundled']}, latest {info['latest']} ({len(releases)} releases)")
        self.log_message("Version check complete. Select a version and press Download.")

    def on_download(self, key: str):
        if self.download_worker and self.download_worker.isRunning():
            QMessageBox.information(self, "Download", "A download is already in progress.")
            return
        combo = self.ver_combos.get(key)
        if not combo or combo.count() == 0:
            return
        release = combo.currentData()
        if not release or not release.get("assets"):
            QMessageBox.warning(self, "Download", "No downloadable assets for this release.")
            return

        # Prefer the first asset (most releases have a single zip/exe)
        asset = release["assets"][0]
        default_name = asset.get("name") or f"{key}-{release['tag_name']}.zip"
        dest, _ = QFileDialog.getSaveFileName(
            self, "Save payload", default_name, "All files (*)"
        )
        if not dest:
            return

        self.log_message(f"Downloading {asset['name']} → {dest}")
        btn = self.ver_download_btns.get(key)
        if btn:
            btn.setEnabled(False)
            btn.setText("Downloading…")

        self.download_worker = DownloadWorker(asset["url"], Path(dest))
        self.download_worker.finished.connect(lambda ok, msg, k=key: self.on_download_finished(k, ok, msg))
        self.download_worker.start()

    def on_download_finished(self, key: str, ok: bool, message: str):
        btn = self.ver_download_btns.get(key)
        if btn:
            btn.setEnabled(True)
            btn.setText("Download")
        if ok:
            self.log_message(f"Downloaded: {message}")
            QMessageBox.information(self, "Download", f"Saved to:\n{message}")
        else:
            self.log_message(f"Download failed: {message}")
            QMessageBox.warning(self, "Download", message)

    def on_versions_error(self, message: str):
        self.check_ver_btn.setEnabled(True)
        self.check_ver_btn.setText("Check for updates")
        self.log_message(f"Version check failed: {message}")
        QMessageBox.warning(self, "Version check", message)

    def open_cic_usb(self):
        if self.cic_window is None:
            self.cic_window = CicUsbWindow(self)
        self.cic_window.show()
        self.cic_window.raise_()
        self.cic_window.activateWindow()

    def open_about(self):
        dlg = AboutDialog(self)
        dlg.exec()
