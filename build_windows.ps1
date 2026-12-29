# Windows EXE build for Universal Installer
# Run this on a Windows machine with Python 3.8+ and the project folder.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

Write-Host "Building EXE..."
python -m PyInstaller --noconfirm --onefile --windowed `
    --name "BMW-Universal-AACP-Installer" `
    --add-data "payloads;payloads" `
    --add-data "ui;ui" `
    --add-data "core;core" `
    --hidden-import=PySide6.QtCore `
    --hidden-import=PySide6.QtGui `
    --hidden-import=PySide6.QtWidgets `
    main.py

Write-Host ""
Write-Host "Done. EXE is in dist\BMW-Universal-AACP-Installer.exe"
