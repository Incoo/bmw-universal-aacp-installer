"""
CIC USB Stick Preparation Window
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QGroupBox, QTextEdit, QRadioButton, QButtonGroup,
    QMessageBox, QFileDialog, QProgressBar
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from core.stick_preparer import StickPreparer

class CicUsbWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Prepare CIC USB Stick")
        self.setMinimumSize(640, 560)
        self.preparer = StickPreparer()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(16, 12, 16, 12)

        # Drive selection
        drive_group = QGroupBox("USB Drive")
        drive_layout = QHBoxLayout(drive_group)
        self.drive_combo = QComboBox()
        self.drive_combo.setMinimumWidth(200)
        self.refresh_drives()
        drive_layout.addWidget(QLabel("Drive:"))
        drive_layout.addWidget(self.drive_combo, 1)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_drives)
        drive_layout.addWidget(refresh_btn)
        layout.addWidget(drive_group)

        # Stick type
        type_group = QGroupBox("Stick Type")
        type_layout = QVBoxLayout(type_group)
        self.type_group = QButtonGroup(self)
        types = [
            ("coding", "Coding only (EWESB) — REMOTE_HMI, SVS, A4A…"),
            ("combined", "CarPlay + Android Auto (on-screen menu)"),
            ("carplay", "CarPlay only"),
            ("android_auto", "Android Auto only"),
        ]
        for i, (key, label) in enumerate(types):
            rb = QRadioButton(label)
            rb.setProperty("key", key)
            self.type_group.addButton(rb, i)
            type_layout.addWidget(rb)
            if i == 1:
                rb.setChecked(True)
        layout.addWidget(type_group)

        # Options
        opt_group = QGroupBox("Options")
        opt_layout = QHBoxLayout(opt_group)
        opt_layout.addWidget(QLabel("Drive side:"))
        self.side_combo = QComboBox()
        self.side_combo.addItems(["LHD", "RHD"])
        opt_layout.addWidget(self.side_combo)
        opt_layout.addWidget(QLabel("Auto-open:"))
        self.autoopen_combo = QComboBox()
        self.autoopen_combo.addItems(["ON", "OFF"])
        opt_layout.addWidget(self.autoopen_combo)
        opt_layout.addStretch()
        layout.addWidget(opt_group)

        # Actions
        actions = QHBoxLayout()
        prepare_btn = QPushButton("Prepare stick")
        prepare_btn.setMinimumHeight(34)
        prepare_btn.clicked.connect(self.on_prepare)
        actions.addWidget(prepare_btn)

        verify_btn = QPushButton("Verify stick")
        verify_btn.clicked.connect(self.on_verify)
        actions.addWidget(verify_btn)

        clear_btn = QPushButton("Clear stick…")
        clear_btn.clicked.connect(self.on_clear)
        actions.addWidget(clear_btn)
        layout.addLayout(actions)

        # Progress + log
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 9))
        self.log.setMinimumHeight(120)
        layout.addWidget(self.log)

        # Instructions
        instr = QLabel(
            "<b>Next steps</b><br>"
            "1. Start the car and wait until the CIC screen is fully on.<br>"
            "2. Plug the stick into the glovebox USB port.<br>"
            "3. Follow the menu on the CIC screen.<br>"
            "4. Do not remove the stick until the menu closes or the CIC restarts."
        )
        instr.setWordWrap(True)
        instr.setStyleSheet("background: #f4f4f4; padding: 8px; border-radius: 4px;")
        layout.addWidget(instr)

        # Footer
        footer = QHBoxLayout()
        footer.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        footer.addWidget(close_btn)
        layout.addLayout(footer)

        self.log_message("Select a USB drive and stick type, then press Prepare stick.")

    def log_message(self, text: str):
        self.log.append(text)

    def refresh_drives(self):
        self.drive_combo.clear()
        # Demo: common mount points. Real version should enumerate removable drives.
        candidates = ["/media", "/mnt", "/run/media"]
        found = []
        import os
        for base in candidates:
            if os.path.isdir(base):
                for name in os.listdir(base):
                    path = os.path.join(base, name)
                    if os.path.isdir(path):
                        found.append(path)
        if not found:
            found = ["/tmp/demo-usb"]  # fallback for testing
            os.makedirs("/tmp/demo-usb", exist_ok=True)
        self.drive_combo.addItems(found)

    def selected_type(self) -> str:
        btn = self.type_group.checkedButton()
        return btn.property("key") if btn else "combined"

    def on_prepare(self):
        drive = self.drive_combo.currentText()
        if not drive:
            QMessageBox.warning(self, "No drive", "Select a USB drive first.")
            return
        stick_type = self.selected_type()
        reply = QMessageBox.question(
            self, "Confirm",
            f"Prepare {stick_type} stick on:\n{drive}\n\nExisting matching files will be replaced.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.log_message(f"Preparing {stick_type} on {drive}…")

        options = {
            "drive_side": self.side_combo.currentText(),
            "autoopen": self.autoopen_combo.currentText(),
        }
        ok, msg = self.preparer.prepare(drive, stick_type, options)
        self.progress.setVisible(False)
        self.log_message(msg)
        if ok:
            QMessageBox.information(self, "Done", msg)
        else:
            QMessageBox.warning(self, "Error", msg)

    def on_verify(self):
        drive = self.drive_combo.currentText()
        stick_type = self.selected_type()
        ok, msg = self.preparer.verify(drive, stick_type)
        self.log_message(msg)
        if ok:
            QMessageBox.information(self, "Verify", msg)
        else:
            QMessageBox.warning(self, "Verify", msg)

    def on_clear(self):
        drive = self.drive_combo.currentText()
        reply = QMessageBox.question(
            self, "Clear stick",
            f"Remove known payload files from:\n{drive}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.log_message(f"Clear requested for {drive} (demo: limited cleanup)")
            QMessageBox.information(self, "Clear", "Clear logic is a placeholder in this skeleton.")
