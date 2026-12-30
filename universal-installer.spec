# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec. Run build_windows.ps1, or on Windows: pyinstaller universal-installer.spec
from pathlib import Path

root = Path(SPECPATH)

a = Analysis(
    ['main.py'],
    pathex=[str(root)],
    datas=[
        (str(root / 'payloads'), 'payloads'),
        (str(root / 'ui' / 'assets'), 'ui/assets'),
    ],
    excludes=['tkinter'],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='BMW-Universal-AACP-Installer',
    upx=False,              # UPX makes virus scanners suspicious and can damage Qt's DLLs
    console=False,
)
