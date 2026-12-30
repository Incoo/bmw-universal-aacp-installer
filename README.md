# BMW Universal AACP Installer

**One Windows installer for Apple CarPlay and Android Auto on BMW head units.**

CIC_HIGH · NBT · NBT Evo ID4 · EntryNav2 CarPlay · EntryNav2 Android Auto

## What you get

- A single Windows program that installs CarPlay / Android Auto on the common BMW head units
- **NBT-style interface** — left list menu with the dark background and red selection bar of the original NBT main menu
- **Installing** — detect or pick the head unit, connect over ENET, install or update
- **CIC USB Stick** — prepare a FAT32 USB stick for CIC (coding only, CarPlay, Android Auto, or combined)
- **Payload Versions** — see the version on the head unit, the version stored in this installer, and the latest online. Download saves into a `temp/` folder next to the program
- **About** — version and credits

## Does it work in my car?

| Head unit | iDrive | Method |
|-----------|--------|--------|
| CIC_HIGH | 3 | USB stick (FAT32) |
| NBT | 4 | ENET / SSH |
| NBT Evo ID4 | 4 | ENET / SSH |
| EntryNav2 CarPlay | EntryEvo | ENET / SSH |
| EntryNav2 Android Auto | EntryEvo | ENET / SSH |

You need a successful prior install path for each system. This program packages the community payloads and walks you through the steps.

## Install

1. Download the Windows EXE from [Releases](https://github.com/Incoo/bmw-universal-aacp-installer/releases).
2. Run it on a Windows PC.
3. Pick the menu item that matches what you want to do.

**NBT / NBT Evo ID4 / EntryNav2**

- Connect the car with an ENET cable.
- Enter the head unit IP (default `169.254.199.99`) and root password.
- Press **Detect**, then **Install / Update**.

**CIC_HIGH**

- Open **CIC USB Stick**.
- Insert a FAT32 USB stick, choose the stick type, and prepare it.
- Insert the stick in the car and follow the on-screen prompts.

## Payload versions

The **Payload Versions** page checks three things:

- Installed on the head unit (when connected)
- Stored in this installer
- Latest online (GitHub)

**Download** fetches the selected release into `temp/<system>/` next to the EXE and updates the installer version. No confirmation dialog.

## Building (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

Requires Python 3.10+ and PySide6. The script builds a windowed EXE with PyInstaller.

## Credits

This installer wraps community projects. Full credit belongs to the original authors:

- **NBT** — [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp), [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)
- **NBT Evo ID4** — [cars-done/NBT-EVO-ID4-AACP](https://github.com/cars-done/NBT-EVO-ID4-AACP)
- **CIC** — [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi)
- **EntryNav2 CarPlay** — [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)
- **EntryNav2 Android Auto** — [Jiraiya43/EntryNav2-Android-Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto)
- **CIC coding** — EWESB Coder

Installer by **Incoo**.

## Disclaimer

Use at your own risk. These are community reverse-engineering projects. Flashing or coding a head unit can brick it or void warranty. Always back up first.

This project is not affiliated with BMW AG, MINI, or Apple Inc.
