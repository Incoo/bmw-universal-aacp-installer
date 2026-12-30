# BMW Universal AACP Installer

**One Windows installer for Apple CarPlay and Android Auto on BMW head units.**

CIC_HIGH · NBT · NBT Evo ID4 · EntryNav2 CarPlay · EntryNav2 Android Auto

## What you get

One Windows program that finds the right installer for your head unit, downloads it from the original project, checks it and starts it.

- **Install**: pick or detect the head unit, then install or update
- **CIC USB Stick**: prepare, verify or clear a FAT32 stick for the CIC
- **Payload Versions**: what is on the car, what is downloaded, and what is online
- **About**: version and credits

This program never writes to a head unit itself. The upstream installers do that, with their own safety checks.

## Does it work in my car?

| Head unit | iDrive | How it installs |
|-----------|--------|-----------------|
| CIC_HIGH | 3 | USB stick prepared here |
| NBT | 4 | valinet's installer, over ENET |
| NBT Evo ID4 | 4 | cars-done's installer, over ENET |
| EntryNav2 CarPlay | EntryEvo | oguzkarcan's installer, over ENET |
| EntryNav2 Android Auto | EntryEvo | by hand over SSH: opens the project's instructions |

ENET installs need root access over SSH. This program does not open it for you.

## Install

1. Get the EXE from [Releases](https://github.com/Incoo/bmw-universal-aacp-installer/releases), or [build it](#building-windows).
2. Run it on a Windows PC. Connect to the internet once, to download the package, before you go to the car.

**NBT / NBT Evo ID4 / EntryNav2 CarPlay**

1. Choose the head unit. If you are not sure, connect the ENET cable, enter the IP address (default `169.254.199.99`) and root password, and press **Detect**. It only reads.
2. Press **Install / Update**. The upstream installer opens; enter the IP address and password there.

**CIC_HIGH**

1. Open **CIC USB Stick**, plug in a FAT32 stick and press **Prepare stick**. Every file is read back afterwards.
2. Follow the steps shown in the program.

What the CIC menu offers depends on the release: 2026.12.16 and 2026.12.19-pr2 contain CarPlay but not Android Auto. The program tells you.

CarPlay and Android Auto on the CIC also need identity files that no release contains (`MFI/` and `AAHU.CRT` / `AAHU.KEY`). The program tells you if they are missing and never deletes yours.

## Payload versions

**Check online versions** lists the releases on GitHub. The newest stable release is preselected, or the newest pre-release if a project has no stable one.

**Download** saves the file to `temp/<system>/` next to the EXE and compares it with the SHA-256 on GitHub. If that folder cannot be written, `%LOCALAPPDATA%` is used. The file is checked again before every use.

## Building (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

Requires Python 3.10+. To run from source: `pip install -r requirements.txt`, then `python main.py`.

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
