"""CIC USB stick page."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QGroupBox, QHBoxLayout, QLabel, QMessageBox, QPushButton, QRadioButton, QVBoxLayout, QWidget
)

from core import stick_preparer as stick
from core.version_checker import ensure_downloaded


class CicPage(QWidget):
    def __init__(self, window):
        super().__init__()
        self.window_ = window
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 16, 24, 12)

        group = QGroupBox("USB stick")
        row = QHBoxLayout(group)
        self.drive_combo = QComboBox()
        row.addWidget(self.drive_combo, 1)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_drives)
        row.addWidget(refresh)
        layout.addWidget(group)

        group = QGroupBox("What goes on it")
        box = QVBoxLayout(group)
        self.types = QButtonGroup(self)
        self.menu_radio = QRadioButton("CarPlay / Android Auto: install, update or remove in a menu on the CIC screen")
        self.coding_radio = QRadioButton("Coding only (EWESB): REMOTE_HMI, SVS, A4A…")
        for radio in (self.menu_radio, self.coding_radio):
            self.types.addButton(radio)
            box.addWidget(radio)
        self.coding_note = QLabel()
        self.coding_note.setProperty("muted", True)
        self.coding_note.setWordWrap(True)
        box.addWidget(self.coding_note)
        self.menu_radio.setChecked(True)
        layout.addWidget(group)

        self.options = QGroupBox("CarPlay options")
        row = QHBoxLayout(self.options)
        row.addWidget(QLabel("Driver sits on the:"))
        self.side_combo = QComboBox()
        self.side_combo.addItems(["Left (LHD)", "Right (RHD)"])
        row.addWidget(self.side_combo)
        row.addSpacing(16)
        row.addWidget(QLabel("Open CarPlay by itself:"))
        self.open_combo = QComboBox()
        self.open_combo.addItems(["On", "Off"])
        row.addWidget(self.open_combo)
        row.addStretch()
        layout.addWidget(self.options)
        self.side_combo.setCurrentIndex(1 if window.remembered["right_hand"] else 0)
        self.open_combo.setCurrentIndex(0 if window.remembered["auto_open"] else 1)
        self.menu_radio.toggled.connect(self.options.setEnabled)

        row = QHBoxLayout()
        self.clear_btn = QPushButton("Clear stick…")
        self.clear_btn.clicked.connect(self.on_clear)
        self.verify_btn = QPushButton("Verify stick")
        self.verify_btn.clicked.connect(self.on_verify)
        self.prepare_btn = QPushButton("Prepare stick")
        self.prepare_btn.setProperty("primary", True)
        self.prepare_btn.clicked.connect(self.on_prepare)
        row.addWidget(self.clear_btn)
        row.addStretch()
        row.addWidget(self.verify_btn)
        row.addWidget(self.prepare_btn)
        layout.addLayout(row)

        steps = QLabel(
            "<b>Then, in the car</b><br>"
            "1. Switch on the ignition and wait until the CIC has fully started.<br>"
            "2. Plug the stick into the USB port in the glovebox.<br>"
            "3. Follow the menu on the CIC screen.<br>"
            "4. Leave the stick in until the menu closes or the CIC restarts."
        )
        steps.setObjectName("note")
        steps.setTextFormat(Qt.RichText)
        steps.setWordWrap(True)
        layout.addWidget(steps)
        layout.addStretch()
        self.refresh_drives()

    def refresh_drives(self):
        self.drive_combo.clear()
        for drive in stick.list_drives():
            self.drive_combo.addItem(str(drive), drive)
        found = self.drive_combo.count() > 0
        if not found:
            self.drive_combo.addItem("No USB stick found. Plug one in and press Refresh.")
        self.drive_combo.setEnabled(found)
        for button in (self.prepare_btn, self.verify_btn, self.clear_btn):
            button.setEnabled(found)
        coding = stick.coding_folder() is not None
        self.coding_radio.setEnabled(coding)
        self.coding_note.setVisible(not coding)
        self.coding_note.setText("Coding needs the EWESB files, which are not included: put copie_scr.sh and CFW into "
                                 "payloads/cic/coding next to this program, then press Refresh.")
        if not coding:
            self.menu_radio.setChecked(True)

    def _files(self, log, progress, kind, right_hand, auto_open):
        if kind == stick.MENU:
            ensure_downloaded("cic", progress, log)
        files = stick.load_package(kind)
        return stick.apply_options(files, right_hand, auto_open) if kind == stick.MENU else files

    def _choice(self):
        """What is chosen now, read here because the job runs in another thread."""
        kind = stick.CODING if self.coding_radio.isChecked() else stick.MENU
        return kind, self.side_combo.currentIndex() == 1, self.open_combo.currentIndex() == 0

    def _ask(self, title: str, text: str) -> bool:
        return QMessageBox.question(self, title, text, QMessageBox.Yes | QMessageBox.No,
                                    QMessageBox.No) == QMessageBox.Yes

    def on_prepare(self):
        drive, choice = self.drive_combo.currentData(), self._choice()
        if drive is None or not self._ask(
                "Prepare stick", f"Write to {drive}?\n\nThe installer files on it ({', '.join(stick.OWNED)}) are "
                                 "replaced. Everything else stays."):
            return

        def job(log, progress):
            files = self._files(log, progress, *choice)
            stick.check_drive(drive)
            log(f"Writing {len(files)} files to {drive.root}…")
            stick.write(drive.root, files, progress)
            wrong = stick.verify(drive.root, files)
            if wrong:
                stick.clear(drive.root)
                raise stick.StickError(f"{len(wrong)} files did not read back correctly, so the stick was cleared. "
                                       "Try another stick.")
            return stick.notes(drive.root, files)

        def done(notes):
            self.window_.say("The stick is ready and every file was read back. Eject it in Windows before you unplug it.")
            for note in notes:
                self.window_.say(note)
            if notes:
                QMessageBox.warning(self, "The stick is ready. Please note", "\n\n".join(notes))

        self.window_.start("Preparing the stick…", job, done)

    def on_verify(self):
        drive, choice = self.drive_combo.currentData(), self._choice()

        def job(log, progress):
            files = self._files(log, progress, *choice)
            return stick.verify(drive.root, files), len(files), stick.notes(drive.root, files)

        def done(result):
            wrong, total, notes = result
            if wrong:
                more = f" and {len(wrong) - 5} more" if len(wrong) > 5 else ""
                self.window_.say(f"{len(wrong)} of {total} files are missing or differ: {', '.join(wrong[:5])}{more}")
            else:
                self.window_.say(f"All {total} files on the stick are correct.")
            for note in notes:
                self.window_.say(note)

        self.window_.start("Verifying the stick…", job, done)

    def on_clear(self):
        drive = self.drive_combo.currentData()
        if drive is None or not self._ask(
                "Clear stick", f"Remove the installer files ({', '.join(stick.OWNED)}) from {drive}?\n\n"
                               "Everything else stays."):
            return

        def job(log, progress):
            stick.check_drive(drive)
            return stick.clear(drive.root)

        self.window_.start("Clearing the stick…", job, lambda removed: self.window_.say(
            "Removed: " + ", ".join(removed) if removed else "There were no installer files on the stick."))
