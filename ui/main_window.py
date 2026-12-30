"""
Main window of the Universal Installer.
Tabs: Installing · Preparing CIC USB Stick · Payload Versions · About
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QTextEdit, QLineEdit,
    QMessageBox, QTabWidget, QFormLayout
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ui.cic_usb_window import CicUsbWindow
from core.detector import detect_head_unit, HeadUnit
from core.install_dispatcher import (
    check_nbt_evo, install_nbt_evo, check_nbt, install_nbt, InstallError
)
from core.version_checker import (
    check_all, BUNDLED, download_asset,
    load_stored_versions, save_stored_version, payload_download_dir,
)
from core.version import VERSION, CREDITS, INSTALLER_AUTHOR, INSTALLER_URL
from pathlib import Path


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
        self.finished.emit(ok, str(self.dest) if ok else "Download failed")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"BMW Universal AACP Installer  {VERSION}")
        self.setMinimumSize(820, 560)
        self.version_worker = None
        self.download_worker = None
        self._release_data = {}
        self.stored = load_stored_versions()

        tabs = QTabWidget()
        self.setCentralWidget(tabs)

        tabs.addTab(self._build_install_tab(), "Installing")
        tabs.addTab(self._build_cic_tab(), "Preparing CIC USB Stick")
        tabs.addTab(self._build_versions_tab(), "Payload Versions")
        tabs.addTab(self._build_about_tab(), "About")

    def _build_install_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 12, 16, 12)

        header = QLabel("Install / Update")
        header.setFont(QFont("Segoe UI", 16, QFont.Bold))
        layout.addWidget(header)
        sub = QLabel("CIC_HIGH  ·  NBT  ·  NBT Evo ID4")
        sub.setStyleSheet("color: #666;")
        layout.addWidget(sub)

        sys_group = QGroupBox("Head Unit")
        sys_layout = QHBoxLayout(sys_group)
        self.system_combo = QComboBox()
        self.system_combo.addItems(["Auto-detect", "CIC_HIGH", "NBT", "NBT Evo ID4"])
        sys_layout.addWidget(QLabel("Select:"))
        sys_layout.addWidget(self.system_combo, 1)
        detect_btn = QPushButton("Detect")
        detect_btn.clicked.connect(self.on_detect)
        sys_layout.addWidget(detect_btn)
        layout.addWidget(sys_group)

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

        actions = QHBoxLayout()
        self.install_btn = QPushButton("Install / Update")
        self.install_btn.setMinimumHeight(36)
        self.install_btn.clicked.connect(self.on_install)
        actions.addWidget(self.install_btn)
        layout.addLayout(actions)

        self.install_log = QTextEdit()
        self.install_log.setReadOnly(True)
        self.install_log.setFont(QFont("Consolas", 9))
        self.install_log.setMinimumHeight(160)
        layout.addWidget(self.install_log)
        self.log_message("Ready. Select a head unit or press Detect.")
        return w

    def _build_cic_tab(self) -> QWidget:
        cic = CicUsbWindow()
        cic.setWindowFlags(Qt.Widget)
        cic.setWindowModality(Qt.NonModal)
        return cic

    def _build_versions_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(10)
        layout.setContentsMargins(16, 12, 16, 12)

        header = QLabel("Payload Versions")
        header.setFont(QFont("Segoe UI", 16, QFont.Bold))
        layout.addWidget(header)
        note = QLabel(
            "Shows the version on the head unit (when connected), "
            "the version stored in this installer, and the latest online. "
            "Download replaces the payload inside the installer."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #555;")
        layout.addWidget(note)

        self.ver_labels = {}
        self.ver_combos = {}
        self.ver_download_btns = {}

        for key, label in [("nbt", "NBT"), ("nbt_evo", "NBT Evo ID4"), ("cic", "CIC")]:
            group = QGroupBox(label)
            form = QFormLayout(group)

            installed_lbl = QLabel("— (connect to check)")
            installed_lbl.setStyleSheet("color: #666;")
            in_installer_lbl = QLabel(self.stored.get(key, BUNDLED.get(key, "?")))
            online_lbl = QLabel("—")
            online_lbl.setStyleSheet("color: #444;")

            form.addRow("Installed on head unit:", installed_lbl)
            form.addRow("In this installer:", in_installer_lbl)
            form.addRow("Latest online:", online_lbl)

            row = QHBoxLayout()
            combo = QComboBox()
            combo.setMinimumWidth(200)
            combo.addItem("check first")
            combo.setEnabled(False)
            self.ver_combos[key] = combo
            row.addWidget(combo, 1)
            dl_btn = QPushButton("Download into installer")
            dl_btn.setEnabled(False)
            dl_btn.clicked.connect(lambda checked=False, k=key: self.on_download(k))
            self.ver_download_btns[key] = dl_btn
            row.addWidget(dl_btn)
            form.addRow("Select version:", row)

            self.ver_labels[key] = {
                "installed": installed_lbl,
                "in_installer": in_installer_lbl,
                "online": online_lbl,
            }
            layout.addWidget(group)

        check_btn = QPushButton("Check versions")
        check_btn.clicked.connect(self.on_check_versions)
        self.check_ver_btn = check_btn
        layout.addWidget(check_btn)

        self.ver_log = QTextEdit()
        self.ver_log.setReadOnly(True)
        self.ver_log.setFont(QFont("Consolas", 9))
        self.ver_log.setMinimumHeight(100)
        layout.addWidget(self.ver_log)
        return w

    def _build_about_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 16, 20, 16)

        title = QLabel("BMW Universal AACP Installer")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        layout.addWidget(title)

        version = QLabel(f"Version {VERSION}")
        version.setStyleSheet("color: #555;")
        layout.addWidget(version)

        author = QLabel(f"By {INSTALLER_AUTHOR}")
        layout.addWidget(author)

        browser = QTextEdit()
        browser.setReadOnly(True)
        browser.setHtml(self._about_html())
        layout.addWidget(browser, 1)
        return w

    def _about_html(self) -> str:
        lines = [
            "<h3>Credits</h3>",
            "<p>This installer unifies community projects for adding Apple CarPlay and Android Auto "
            "to BMW head units. Full credit belongs to the original authors:</p>",
            "<ul>",
        ]
        for c in CREDITS:
            link = f'<a href="{c["url"]}">{c["project"]}</a>' if c["url"] else c["project"]
            lines.append(f"<li><b>{link}</b> by {c['author']}<br/><i>{c['description']}</i></li>")
        lines.append("</ul>")
        lines.append("<hr/>")
        lines.append(f'<p>Installer source: <a href="{INSTALLER_URL}">{INSTALLER_URL}</a></p>')
        lines.append("<p style='color:#666; font-size:small;'>"
                     "Use at your own risk. These are community reverse-engineering projects. "
                     "Always back up your head unit before flashing.</p>")
        return "\n".join(lines)

    def log_message(self, text: str):
        self.install_log.append(text)

    def ver_log_message(self, text: str):
        self.ver_log.append(text)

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
            self.log_message("CIC_HIGH uses USB stick. Switch to the 'Preparing CIC USB Stick' tab.")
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
        self.ver_log_message("Checking GitHub releases and installer payloads…")
        self.check_ver_btn.setEnabled(False)
        self.check_ver_btn.setText("Checking…")
        self.version_worker = VersionCheckWorker()
        self.version_worker.finished.connect(self.on_versions_ready)
        self.version_worker.error.connect(self.on_versions_error)
        self.version_worker.start()

    def on_versions_ready(self, status: dict):
        self.check_ver_btn.setEnabled(True)
        self.check_ver_btn.setText("Check versions")
        self.stored = load_stored_versions()

        for key, info in status.items():
            labels = self.ver_labels.get(key)
            combo = self.ver_combos.get(key)
            dl_btn = self.ver_download_btns.get(key)
            if not labels or not combo:
                continue

            releases = info.get("releases") or []
            self._release_data[key] = releases

            in_inst = self.stored.get(key, info.get("bundled", "?"))
            labels["in_installer"].setText(in_inst)

            latest = info.get("latest", "unavailable")
            if latest == "unavailable":
                labels["online"].setText("unavailable")
                labels["online"].setStyleSheet("color: #888;")
            else:
                labels["online"].setText(latest)
                if latest == in_inst or in_inst in latest or latest in in_inst:
                    labels["online"].setStyleSheet("color: #2a7;")
                else:
                    labels["online"].setStyleSheet("color: #c60;")

            labels["installed"].setText("— (connect on Installing tab to check)")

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

            self.ver_log_message(
                f"{info['name']}: in installer {in_inst}, online {latest} ({len(releases)} releases)"
            )
        self.ver_log_message("Version check complete. Select a version and press Download into installer.")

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

        asset = release["assets"][0]
        dest_dir = payload_download_dir(key)
        dest = dest_dir / (asset.get("name") or f"{key}-{release['tag_name']}.zip")

        reply = QMessageBox.question(
            self, "Replace installer payload",
            f"Download {asset.get('name')} and replace the payload stored in this installer for {key}?\n\n"
            f"It will be saved to:\n{dest}",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.ver_log_message(f"Downloading {asset['name']} → {dest}")
        btn = self.ver_download_btns.get(key)
        if btn:
            btn.setEnabled(False)
            btn.setText("Downloading…")

        self.download_worker = DownloadWorker(asset["url"], dest)
        self.download_worker.finished.connect(
            lambda ok, msg, k=key, tag=release["tag_name"].lstrip("v"): self.on_download_finished(k, tag, ok, msg)
        )
        self.download_worker.start()

    def on_download_finished(self, key: str, tag: str, ok: bool, message: str):
        btn = self.ver_download_btns.get(key)
        if btn:
            btn.setEnabled(True)
            btn.setText("Download into installer")
        if ok:
            save_stored_version(key, tag)
            self.stored = load_stored_versions()
            labels = self.ver_labels.get(key)
            if labels:
                labels["in_installer"].setText(tag)
            self.ver_log_message(f"Payload replaced. Installer now has {key} {tag}")
            QMessageBox.information(self, "Download", f"Saved into installer:\n{message}")
        else:
            self.ver_log_message(f"Download failed: {message}")
            QMessageBox.warning(self, "Download", message)

    def on_versions_error(self, message: str):
        self.check_ver_btn.setEnabled(True)
        self.check_ver_btn.setText("Check versions")
        self.ver_log_message(f"Version check failed: {message}")
        QMessageBox.warning(self, "Version check", message)
