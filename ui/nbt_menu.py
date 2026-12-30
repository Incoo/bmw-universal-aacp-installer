"""
NBT menu widget.
Mimics the real BMW NBT main menu behavior:
- Selection bar slides between items (does not jump)
- Controller-style input: Up/Down to move, Enter to open, Esc to go back
- Thin separators between items
- Orange-to-dark gradient highlight
"""
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, Signal, QRectF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QFont, QPen


class NbtMenu(QWidget):
    """Vertical list with an animated sliding selection bar, like NBT."""
    activated = Signal(int)
    selectionChanged = Signal(int)

    ITEM_H = 36
    PAD_LEFT = 16

    def __init__(self, items: list[str], parent=None):
        super().__init__(parent)
        self._items = list(items)
        self._sel = 0
        self._bar_y = 0.0
        self._anim = QPropertyAnimation(self, b"barY")
        self._anim.setDuration(140)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumHeight(self.ITEM_H * max(1, len(self._items)))
        self.setMinimumWidth(220)

    def items(self) -> list[str]:
        return self._items

    def setItems(self, items: list[str]):
        self._items = list(items)
        self._sel = min(self._sel, max(0, len(self._items) - 1))
        self._bar_y = float(self._sel * self.ITEM_H)
        self.setMinimumHeight(self.ITEM_H * max(1, len(self._items)))
        self.update()

    def selectedIndex(self) -> int:
        return self._sel

    def getBarY(self) -> float:
        return self._bar_y

    def setBarY(self, y: float):
        self._bar_y = y
        self.update()

    barY = Property(float, getBarY, setBarY)

    def moveSelection(self, delta: int):
        if not self._items:
            return
        new = max(0, min(len(self._items) - 1, self._sel + delta))
        if new == self._sel:
            return
        self._sel = new
        self._anim.stop()
        self._anim.setStartValue(self._bar_y)
        self._anim.setEndValue(float(self._sel * self.ITEM_H))
        self._anim.start()
        self.selectionChanged.emit(self._sel)

    def activate(self):
        if self._items:
            self.activated.emit(self._sel)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Up, Qt.Key_Left):
            self.moveSelection(-1)
        elif e.key() in (Qt.Key_Down, Qt.Key_Right):
            self.moveSelection(1)
        elif e.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.activate()
        else:
            super().keyPressEvent(e)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            idx = int(e.position().y() // self.ITEM_H)
            if 0 <= idx < len(self._items):
                if idx != self._sel:
                    self._sel = idx
                    self._anim.stop()
                    self._anim.setStartValue(self._bar_y)
                    self._anim.setEndValue(float(self._sel * self.ITEM_H))
                    self._anim.start()
                    self.selectionChanged.emit(self._sel)
                else:
                    self.activate()
        super().mousePressEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0))

        if self._items:
            bar = QRectF(0, self._bar_y, self.width(), self.ITEM_H)
            g = QLinearGradient(bar.left(), 0, bar.right(), 0)
            g.setColorAt(0.0, QColor(255, 106, 0))
            g.setColorAt(0.35, QColor(255, 60, 0))
            g.setColorAt(0.7, QColor(160, 24, 0))
            g.setColorAt(1.0, QColor(40, 0, 0))
            p.fillRect(bar, g)

        font = QFont("Segoe UI", 13)
        p.setFont(font)
        for i, text in enumerate(self._items):
            y = i * self.ITEM_H
            p.setPen(QPen(QColor(42, 42, 42), 1))
            p.drawLine(0, y + self.ITEM_H - 1, self.width(), y + self.ITEM_H - 1)
            p.setPen(QColor(255, 255, 255))
            p.drawText(self.PAD_LEFT, y, self.width() - self.PAD_LEFT, self.ITEM_H,
                       Qt.AlignVCenter | Qt.AlignLeft, text)
        p.end()
