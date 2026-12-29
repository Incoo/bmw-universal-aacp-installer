#!/usr/bin/env python3
"""
Universal Installer for BMW CIC_HIGH, NBT, and NBT Evo ID4
CarPlay / Android Auto
"""
import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from core.version import VERSION

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("BMW Universal AACP Installer")
    app.setApplicationVersion(VERSION)
    app.setOrganizationName("nbt-aacp")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
