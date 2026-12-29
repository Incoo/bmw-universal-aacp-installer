"""
About dialog for the Universal Installer.
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextBrowser, QHBoxLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from core.version import VERSION, VERSION_DATE, CREDITS, INSTALLER_AUTHOR, INSTALLER_URL


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About BMW Universal AACP Installer")
        self.setMinimumSize(520, 420)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 16, 20, 16)

        title = QLabel("BMW Universal AACP Installer")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        layout.addWidget(title)

        version = QLabel(f"Version {VERSION}  ·  {VERSION_DATE}")
        version.setStyleSheet("color: #555;")
        layout.addWidget(version)

        author = QLabel(f"By {INSTALLER_AUTHOR}")
        author.setStyleSheet("color: #333;")
        layout.addWidget(author)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(self._build_html())
        layout.addWidget(browser, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def _build_html(self) -> str:
        lines = [
            "<h3>Credits</h3>",
            "<p>This installer unifies community projects for adding Apple CarPlay and Android Auto "
            "to BMW head units. Full credit belongs to the original authors:</p>",
            "<ul>",
        ]
        for c in CREDITS:
            link = f'<a href="{c["url"]}">{c["project"]}</a>' if c["url"] else c["project"]
            lines.append(f"<li><b>{link}</b> by {c['author']}<br/><i>{c['description']}</i></li>")
        lines.append("</ul>")
        lines.append("<hr/>")
        lines.append(f'<p>Installer source: <a href="{INSTALLER_URL}">{INSTALLER_URL}</a></p>')
        lines.append("<p style='color:#666; font-size:small;'>"
                     "Use at your own risk. These are community reverse-engineering projects. "
                     "Always back up your head unit before flashing.</p>")
        return "\n".join(lines)
