"""
NBT screen theme — matches the real BMW NBT main menu.
Dark black, orange selection bar, thin separators, status bar.
"""
NBT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #000000;
    color: #ffffff;
    font-family: \"Segoe UI\", \"BMW Type\", \"Helvetica Neue\", Arial, sans-serif;
    font-size: 14px;
}

/* Menu list — NBT style */
QListWidget {
    background: transparent;
    border: none;
    outline: none;
    color: #e0e0e0;
    font-size: 15px;
}
QListWidget::item {
    padding: 8px 16px;
    border: none;
    border-bottom: 1px solid #2a2a2a;
    margin: 0;
    min-height: 28px;
}
QListWidget::item:selected {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #ff6a00, stop:0.35 #ff3c00, stop:0.7 #c41e00, stop:1 #3a0000);
    color: #ffffff;
    border-bottom: 1px solid #2a2a2a;
}
QListWidget::item:hover:!selected {
    background: #111111;
}

/* Group boxes */
QGroupBox {
    background: #0a0a0a;
    border: 1px solid #222;
    border-radius: 0;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    font-weight: 500;
    color: #ccc;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #ff6a00;
}

/* Buttons */
QPushButton {
    background: #1a1a1a;
    color: #fff;
    border: 1px solid #333;
    border-radius: 2px;
    padding: 8px 16px;
    font-weight: 500;
    min-height: 28px;
}
QPushButton:hover {
    background: #2a2a2a;
    border-color: #ff6a00;
}
QPushButton:pressed {
    background: #ff3c00;
    border-color: #ff3c00;
}
QPushButton:disabled {
    background: #111;
    color: #555;
    border-color: #222;
}
QPushButton[primary=\"true\"] {
    background: #ff3c00;
    border-color: #ff3c00;
    color: #fff;
}
QPushButton[primary=\"true\"]:hover {
    background: #ff6a00;
}

/* Inputs */
QLineEdit, QComboBox, QTextEdit {
    background: #0a0a0a;
    color: #fff;
    border: 1px solid #2a2a2a;
    border-radius: 2px;
    padding: 6px 8px;
    selection-background-color: #ff3c00;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #ff6a00;
}
QComboBox::drop-down { border: none; width: 18px; }
QComboBox QAbstractItemView {
    background: #0a0a0a;
    color: #fff;
    selection-background-color: #ff3c00;
    border: 1px solid #2a2a2a;
}

QLabel { color: #fff; background: transparent; }

QProgressBar {
    background: #0a0a0a;
    border: 1px solid #222;
    border-radius: 2px;
    text-align: center;
    color: #fff;
    height: 12px;
}
QProgressBar::chunk { background: #ff3c00; }

QScrollBar:vertical { background: #000; width: 6px; }
QScrollBar::handle:vertical { background: #333; border-radius: 3px; min-height: 16px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

QRadioButton { color: #fff; spacing: 8px; }
QRadioButton::indicator { width: 14px; height: 14px; }
QRadioButton::indicator:unchecked { border: 2px solid #444; border-radius: 7px; background: #000; }
QRadioButton::indicator:checked { border: 2px solid #ff6a00; border-radius: 7px; background: #ff3c00; }
"""
