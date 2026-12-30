#!/usr/bin/env python3
"""
Universal installer for BMW CIC High, NBT, NBT Evo (iDrive 4) and EntryNav2
CarPlay / Android Auto
"""
import sys

from core.version import VERSION


def self_test() -> int:
    """For the build: is everything in the EXE that the program needs? A windowed EXE has no console, so 0 or 1."""
    try:
        import paramiko  # noqa: F401  (Detect loads it only when it is used)
        from PySide6.QtGui import QPixmap
        from PySide6.QtWidgets import QApplication
        from core.paths import bundle_dir
        from ui.main_window import MainWindow
        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()
        app.processEvents()
        assets = bundle_dir() / "ui" / "assets"
        missing = [n for n in ("arrow.png", "icon.png", "icon.ico") if QPixmap(str(assets / n)).isNull() and not (assets / n).exists()]
        from core import nbt_install
        if not nbt_install.available():        # the bundled NBT installer must be inside the build
            missing.append("vendor/nbt-aacp")
        return 1 if missing else 0
    except Exception:
        return 1


def main():
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    app = QApplication(sys.argv)
    app.setApplicationName("CarPlay & Android Auto Installer for BMW")
    app.setApplicationVersion(VERSION)
    app.setOrganizationName("Incoo")
    from PySide6.QtGui import QIcon
    from core.paths import bundle_dir
    icon = bundle_dir() / "ui" / "assets" / "icon.png"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    window = MainWindow()
    window.show()
    window.check_for_update()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
