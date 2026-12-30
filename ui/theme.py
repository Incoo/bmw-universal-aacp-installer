"""
Modern dark theme for the BMW Universal AACP Installer.
Clean, professional, and easy to scan.
"""

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #1a1d23;
    color: #e8eaed;
    font-family: \"Segoe UI\", \"Inter\", \"Helvetica Neue\", Arial, sans-serif;
    font-size: 13px;
}

/* Top tabs */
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
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #4c8dff;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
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
    background: #3a3f48;
}
QPushButton:pressed {
    background: #23272f;
}
QPushButton:disabled {
    color: #5c6370;
    background: #23272f;
}
QPushButton[primary=\"true\"] {
    background: #4c8dff;
    border: none;
    color: #ffffff;
    font-weight: 600;
}
QPushButton[primary=\"true\"]:hover {
    background: #6aa1ff;
}
QPushButton[primary=\"true\"]:pressed {
    background: #3a7be0;
}

/* Labels */
QLabel {
    color: #e8eaed;
}
QLabel[muted=\"true\"] {
    color: #9aa0a6;
}

/* Status / log */
QTextEdit {
    font-family: \"Cascadia Mono\", \"Consolas\", \"Menlo\", monospace;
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
"""
