# BMW Universal AACP Installer

**Version 1.0.0** · by **Incoo**

A single cross-platform installer for Apple CarPlay / Android Auto on BMW head units (CIC_HIGH, NBT, NBT Evo ID4, and more).

## Direction

This project is aligning with the architecture and UX of [koraykarcan/idrive-installer](https://github.com/koraykarcan/idrive-installer) (Tauri 2 + TypeScript, GPL-3.0).

The full source of **idrive-installer v0.1.0-beta.5** is included under:

```
reference/idrive-installer/
```

That is the reference implementation we are building toward:

- **Tauri desktop app** (macOS / Windows / Linux)
- **On-demand package downloads** from upstream GitHub releases (not bundled)
- **SHA-256 verification** of downloads
- **Sidebar navigation**: Find My Unit · unit pages · Open SSH · How to Install · Logs · About
- **English + Turkish** UI
- **Pre-download** at home, then install in the car
- **Unit finder** (map name + ENET probe)
- **Logs with personal-data redaction**

Our earlier PySide6 Windows-only skeleton remains in the root (`main.py`, `ui/`, `core/`) as a transitional prototype. The long-term app follows the Tauri model in `reference/idrive-installer/`.

## Credits

Upstream packages (downloaded on demand, own licenses):

- **NBT** — [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp) / [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)
- **NBT Evo ID4** — [cars-done/NBT-EVO-ID4-AACP](https://github.com/cars-done/NBT-EVO-ID4-AACP)
- **CIC** — [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi)
- **EntryNav2** — [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay), [Jiraiya43/EntryNav2-Android-Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto)

**idrive-installer** by Koray Karcan and Oğuz Karcan (GPL-3.0).  
See `reference/idrive-installer/NOTICE.md` and `LICENSE`.

Installer wrapper by **Incoo**.

## Development

### Transitional PySide6 app (Windows EXE)

Top tabs: **Installing** · **Preparing CIC USB Stick** · **Payload Versions** · **About**.

Payload Versions shows the version on the head unit (when connected), the version stored in this installer, and the latest online. **Download into installer** replaces the payload kept inside the installer.

```powershell
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

### Reference Tauri app (idrive-installer)

```bash
cd reference/idrive-installer
npm install
npm run tauri dev
```

## License

The reference idrive-installer is **GPL-3.0**. Any work derived from it must stay GPL-3.0.  
Head-unit packages are downloaded separately and keep their own licenses.

This project is not affiliated with BMW AG, MINI, or Apple Inc.
