"""
Main window — NBT-style list menu.
Left panel mimics the BMW NBT main menu (dark, red selection bar).
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QTextEdit, QLineEdit,
    QMessageBox, QStackedWidget, QFormLayout, QListWidget,
    QListWidgetItem, QFrame
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QPixmap
from datetime import datetime

from ui.nbt_menu import NbtMenu
from ui.theme import NBT_STYLESHEET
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
        self.finished.emit(ok, str(self.dest) if ok else "Download failed")


class MainWindow(QMainWindow):
    MENU = [
        ("install", "Installing"),
        ("cic", "CIC USB Stick"),
        ("versions", "Payload Versions"),
        ("about", "About"),
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"BMW Universal AACP Installer  {VERSION}")
        self.setMinimumSize(1100, 520)
        self.setStyleSheet(NBT_STYLESHEET)
        self.version_worker = None
        self.download_worker = None
        self._release_data = {}
        self.stored = load_stored_versions()

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # NBT status bar
        status = QFrame()
        status.setFixedHeight(36)
        status.setStyleSheet("background: #000; border-bottom: 1px solid #222;")
        status_layout = QHBoxLayout(status)
        status_layout.setContentsMargins(16, 0, 16, 0)
        status_layout.setSpacing(16)

        title = QLabel("Main menu")
        title.setStyleSheet("color: #ccc; font-size: 13px;")
        status_layout.addWidget(title)

        status_layout.addStretch()

        self.clock = QLabel()
        self.clock.setStyleSheet("color: #ccc; font-size: 13px;")
        status_layout.addWidget(self.clock)

        self._tick()
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(1000)

        root.addWidget(status)

        # Body: icon left + menu + content
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        # Left circular icon area
        icon_frame = QFrame()
        icon_frame.setFixedWidth(140)
        icon_frame.setStyleSheet("background: #000;")
        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setAlignment(Qt.AlignCenter)
        icon_layout.setContentsMargins(10, 20, 10, 20)

        icon = QLabel()
        icon_path = Path(__file__).parent.parent / "assets" / "nbt_icon.png"
        if icon_path.exists():
            pix = QPixmap(str(icon_path)).scaled(96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            icon.setPixmap(pix)
        else:
            icon.setText("\u25cf")
            icon.setStyleSheet("color: #ff6a00; font-size: 48px;")
        icon.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(icon)
        body.addWidget(icon_frame)

        # Menu list — animated NBT style
        self.menu = NbtMenu([label for _, label in self.MENU])
        self.menu.setFixedWidth(260)
        self.menu.activated.connect(self._on_menu_activated)
        self.menu.selectionChanged.connect(self._on_menu_preview)
        body.addWidget(self.menu)

        # Content
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #000;")
        self.stack.addWidget(self._build_install_tab())
        self.stack.addWidget(self._build_cic_tab())
        self.stack.addWidget(self._build_versions_tab())
        self.stack.addWidget(self._build_about_tab())
        body.addWidget(self.stack, 1)

        root.addLayout(body, 1)
        self.menu.setFocus()

    def _tick(self):
        self.clock.setText(datetime.now().strftime("%H:%M"))

    def _on_menu_preview(self, row: int):
        pass

    def _on_menu_activated(self, row: int):
        if 0 <= row < self.stack.count():
            self.stack.setCurrentIndex(row)

    def _on_menu(self, row: int):
        self._on_menu_activated(row)

    # ... rest of methods remain as in local file
