"""
Modern dark theme for CarPlay & Android Auto Installer for BMW.
Clean, professional, and easy to scan.
"""

from core.paths import bundle_dir

_ARROW = (bundle_dir() / "ui" / "assets" / "arrow.png").as_posix()

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #1a1d23;
    color: #e8eaed;
    font-family: "Segoe UI", "Inter", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
}

/* Top tabs */
QTabBar {
    qproperty-drawBase: 0;
}
QTabWidget::pane {
    border: none;
    background: #1a1d23;
}
QTabBar::tab {
    background: #23272f;
    color: #9aa0a6;
    padding: 10px 22px;
    margin-right: 2px;
    border: none;
    border-bottom: 2px solid transparent;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #1a1d23;
    color: #ffffff;
    border-bottom: 2px solid #4c8dff;
}
QTabBar::tab:hover:!selected {
    color: #c5c9ce;
    background: #2a2f38;
}

/* Group boxes as cards */
QGroupBox {
    background: #23272f;
    border: 1px solid #2e333c;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px 14px 14px 14px;
    font-weight: 600;
    color: #e8eaed;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #a8b0b8;
    font-weight: 500;
}

/* Inputs */
QLineEdit, QComboBox, QTextEdit {
    background: #16191e;
    border: 1px solid #3a3f48;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e8eaed;
    selection-background-color: #4c8dff;
}
QLineEdit:hover, QComboBox:hover {
    border: 1px solid #4a515b;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #4c8dff;
}
QComboBox::drop-down {
    border: none;
    width: 26px;
}
QComboBox::down-arrow {
    image: url("%ARROW%");
    width: 12px;
    height: 12px;
}
QComboBox:disabled {
    color: #5c6370;
}
QRadioButton {
    spacing: 8px;
    padding: 2px 0;
}
QRadioButton::indicator {
    width: 14px;
    height: 14px;
    border: 1px solid #5c6370;
    border-radius: 8px;
    background: #16191e;
}
QRadioButton::indicator:checked {
    border: 1px solid #4c8dff;
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                                stop:0 #4c8dff, stop:0.55 #4c8dff, stop:0.65 #16191e, stop:1 #16191e);
}
QComboBox QAbstractItemView {
    background: #23272f;
    border: 1px solid #3a3f48;
    selection-background-color: #4c8dff;
}

/* Buttons */
QPushButton {
    background: #2e333c;
    border: 1px solid #3a3f48;
    border-radius: 6px;
    padding: 8px 16px;
    color: #e8eaed;
    font-weight: 500;
}
QPushButton:hover {
    background: #3a4149;
    border: 1px solid #5a86c8;
}
QPushButton:pressed {
    background: #20242b;
}
QPushButton:disabled {
    color: #5a616b;
    background: #22262d;
    border: 1px solid #2b2f37;
}
QPushButton[primary="true"] {
    background: #4c8dff;
    border: none;
    color: #ffffff;
    font-weight: 600;
}
QPushButton[primary="true"]:hover {
    background: #6aa1ff;
}
QPushButton[primary="true"]:disabled {
    background: #2e333c;
    color: #5c6370;
}
QPushButton[primary="true"]:pressed {
    background: #3a7be0;
}

/* Labels */
QLabel, QRadioButton {
    color: #e8eaed;
    background: transparent;
}
QRadioButton:disabled, QLabel:disabled {
    color: #5c6370;
}
QLabel#note {
    background: #23272f;
    border: 1px solid #2e333c;
    border-radius: 8px;
    padding: 12px 14px;
}
QFrame#card {
    background: #23272f;
    border: 1px solid #2e333c;
    border-radius: 8px;
}
QLabel#update {
    background: #1f3a66;
    padding: 9px 24px;
}
QFrame#footer {
    background: #12151a;
    border-top: 1px solid #2e333c;
}
QProgressBar {
    background: #23272f;
    border: none;
    border-radius: 2px;
}
QProgressBar::chunk {
    background: #4c8dff;
    border-radius: 3px;
}
QLabel#progresstext {
    color: #9aa0a6;
    font-family: "Cascadia Mono", "Consolas", "Menlo", monospace;
    font-size: 12px;
}
QLabel[muted="true"] {
    color: #9aa0a6;
}

/* Status / log */
QTextEdit {
    font-family: "Cascadia Mono", "Consolas", "Menlo", monospace;
    font-size: 12px;
}

/* Scrollbars */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #3a3f48;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #4a505a;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
""".replace("%ARROW%", _ARROW)
