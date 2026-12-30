#!/usr/bin/env python3
"""
Universal installer for BMW CIC_HIGH, NBT, NBT Evo ID4 and EntryNav2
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
    app.setOrganizationName("Incoo")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
