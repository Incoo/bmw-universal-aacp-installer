"""
BMW-inspired dark theme for the Universal Installer.
"""
BMW_STYLESHEET = """
/* Base */
QMainWindow, QWidget {
    background-color: #0e1116;
    color: #e8eef6;
    font-family: \"Segoe UI\", \"Inter\", \"Helvetica Neue\", Arial, sans-serif;
    font-size: 13px;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #2a3444;
    background: #141a22;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background: #1a2230;
    color: #a8b4c4;
    padding: 10px 22px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border: 1px solid #2a3444;
    border-bottom: none;
    min-width: 120px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #1c69d4;
    color: #ffffff;
    border-color: #1c69d4;
}
QTabBar::tab:hover:!selected {
    background: #243044;
    color: #ffffff;
}

/* Group boxes */
QGroupBox {
    background: #161d28;
    border: 1px solid #2a3444;
    border-radius: 10px;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #c5d0de;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #7eb0ff;
}

/* Buttons */
QPushButton {
    background: #1c69d4;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
    min-height: 28px;
}
QPushButton:hover {
    background: #2b7ae0;
}
QPushButton:pressed {
    background: #1557b0;
}
QPushButton:disabled {
    background: #2a3444;
    color: #6b7a8c;
}

/* Secondary-style via property */
QPushButton[secondary=\"true\"] {
    background: #243044;
    color: #e8eef6;
    border: 1px solid #3a4a60;
}
QPushButton[secondary=\"true\"]:hover {
    background: #2c3b52;
}

/* Inputs */
QLineEdit, QComboBox, QTextEdit {
    background: #0e1116;
    color: #e8eef6;
    border: 1px solid #2a3444;
    border-radius: 6px;
    padding: 6px 8px;
    selection-background-color: #1c69d4;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #1c69d4;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QComboBox QAbstractItemView {
    background: #161d28;
    color: #e8eef6;
    selection-background-color: #1c69d4;
    border: 1px solid #2a3444;
}

/* Labels */
QLabel {
    color: #e8eef6;
    background: transparent;
}

/* Progress */
QProgressBar {
    background: #0e1116;
    border: 1px solid #2a3444;
    border-radius: 6px;
    text-align: center;
    color: #e8eef6;
    height: 16px;
}
QProgressBar::chunk {
    background: #1c69d4;
    border-radius: 5px;
}

/* Scrollbars */
QScrollBar:vertical {
    background: #0e1116;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #2a3444;
    border-radius: 5px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background: #3a4a60;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

/* Radio */
QRadioButton {
    color: #e8eef6;
    spacing: 8px;
}
QRadioButton::indicator {
    width: 16px;
    height: 16px;
}
QRadioButton::indicator:unchecked {
    border: 2px solid #3a4a60;
    border-radius: 8px;
    background: #0e1116;
}
QRadioButton::indicator:checked {
    border: 2px solid #1c69d4;
    border-radius: 8px;
    background: #1c69d4;
}
"""
