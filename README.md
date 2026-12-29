Universal Installer for BMW CIC_HIGH, NBT, and NBT Evo ID4
CarPlay / Android Auto

**Version 1.0.0** (2026-12-29)

A single Windows GUI that wraps three community projects so you can install Apple CarPlay / Android Auto on CIC_HIGH, NBT, and NBT Evo ID4 head units from one place.

## Credits

This installer is a convenience wrapper. The real work lives in the upstream projects:

- **NBT** — [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp)
- **NBT Evo ID4** — [cars-done/NBT-EVO-ID4-AACP](https://github.com/cars-done/NBT-EVO-ID4-AACP)
- **CIC** — [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi)
- **CIC coding** — EWESB Coder (copie_scr.sh + CFW)

Installer by Incoo.

## Features

- System selector (Auto-detect / CIC_HIGH / NBT / NBT Evo ID4)
- ENET connection fields for NBT / NBT Evo
- CIC USB stick preparation window (coding / combined / CarPlay / Android Auto)
- Async GitHub version checker with per-system dropdowns to select a release and download the asset for installation.
- About dialog with credits
- Single-file Windows EXE build

## Build a Windows EXE

On a Windows machine:

```powershell
cd universal-installer
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

The EXE appears in `dist\BMW-Universal-AACP-Installer.exe`.

Alternatively, with the spec file:

```powershell
pip install pyinstaller
pyinstaller universal-installer.spec
```

The build is a single-file windowed app (no console). Payloads under `payloads/` are bundled.

## Structure

- `main.py` — entry point
- `ui/main_window.py` — main installer window
- `ui/about_dialog.py` — About / credits
- `ui/cic_usb_window.py` — CIC USB stick preparation
- `core/version.py` — version and credits
- `core/version_checker.py` — async GitHub release checks
- `core/install_dispatcher.py` — NBT / NBT Evo install paths
- `core/stick_preparer.py` — stick preparation logic
- `core/detector.py` — head unit detection
- `payloads/` — CIC coding, NBT, and NBT Evo installer sources

## Current status

- System selection + ENET fields
- CIC USB stick preparation (real EWESB coding payload packaged under `payloads/cic/coding/`)
- Version checker that queries GitHub releases for NBT (`valinet/nbt-aacp`), NBT Evo (`cars-done/NBT-EVO-ID4-AACP`), and CIC (`wdijahah/bmw-cic-mmi`) asynchronously (background thread) and compares them to the bundled versions.
- NBT install path packaged (`payloads/nbt/installer_src/`) with a thin dispatcher (ready to fully wire)
- Install dispatcher in `core/install_dispatcher.py`
- About dialog with upstream credits
