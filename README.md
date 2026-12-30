<div align="center">

<h1><img src="docs/images/hero.jpg" width="100%" alt="CarPlay & Android Auto Installer for BMW: one installer for CIC, NBT, NBT Evo and EntryNav2"></h1>

[![Head units](https://img.shields.io/badge/head%20units-CIC%20%7C%20NBT%20%7C%20Evo%20ID4%20%7C%20EntryNav2-8e5cf7)](#compatibility)
[![Platform](https://img.shields.io/badge/runs%20on-Windows-0a84ff)](#install)
[![Status](https://img.shields.io/badge/status-not%20tried%20in%20a%20car%20yet-d29922)](#status)
[![Licence](https://img.shields.io/badge/licence-MIT-5b7083)](LICENSE)

[![Does it work in my car?](https://img.shields.io/badge/Does%20it%20work%20in%20my%20car%3F-0a84ff?style=for-the-badge)](#compatibility)
[![Install](https://img.shields.io/badge/Install-2ea44f?style=for-the-badge)](#install)
[![CIC USB stick](https://img.shields.io/badge/CIC%20USB%20stick-8e5cf7?style=for-the-badge)](#cic)
[![Troubleshooting](https://img.shields.io/badge/Troubleshooting-d07f00?style=for-the-badge)](#troubleshooting)
[![Report a problem](https://img.shields.io/badge/Report%20a%20problem-cf222e?style=for-the-badge)](../../issues/new)

# CarPlay &amp; Android Auto Installer for BMW

**One Windows program for CarPlay and Android Auto on BMW head units.**<br>
It gets the right installer from the project that makes it, checks the download and starts it.

</div>

> [!IMPORTANT]
> A free hobby project, not connected to BMW. Changing a head unit can leave it unusable, and you do it
> **at your own risk**. Please read the [disclaimer](#disclaimer) before you start.

<a name="features"></a>
## <img src="docs/images/icons/box.svg" width="28" align="top" alt=""> What you get

<table>
<tr>
<td width="50%" valign="top"><img src="docs/images/icons/layers.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Installs NBT itself</b><br>For the NBT, the app installs over the ENET cable in-app, with a dry run that changes nothing. The others open their own installer.</td>
<td width="50%" valign="top"><img src="docs/images/icons/search.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Finds out what you have</b><br>Detect recognises an NBT or NBT Evo over the ENET cable, and the version installed on it.</td>
</tr>
<tr>
<td valign="top"><img src="docs/images/icons/shield.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Checked downloads</b><br>Each file is compared with the SHA-256 on GitHub, and checked again every time it is used.</td>
<td valign="top"><img src="docs/images/icons/usb.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>CIC sticks made for you</b><br>Prepare, verify or clear a stick. Every file is read back, and your own files stay on it.</td>
</tr>
<tr>
<td valign="top"><img src="docs/images/icons/eye.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Hands off the head unit</b><br>This program only reads from it. Installing is left to the original installers and their safety checks.</td>
<td valign="top"><img src="docs/images/icons/download.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Your choice of version</b><br>Stable releases come first. Older ones and pre-releases are in the list too.</td>
</tr>
<tr>
<td valign="top"><img src="docs/images/icons/car.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Ready for the car</b><br>Download everything at home. At the car you need no internet.</td>
<td valign="top"><img src="docs/images/icons/wrench.svg" width="30" align="middle" alt="">&nbsp;&nbsp;<b>Help when it goes wrong</b><br>A read-only <b>Test SSH</b> check, clear reasons when it fails, and a problem report you can attach to an issue.</td>
</tr>
</table>

<table>
<tr>
<td width="50%"><img src="docs/images/app-cic.png" width="100%" alt="The CIC USB Stick page: choice of stick, content and CarPlay options"></td>
<td width="50%"><img src="docs/images/app-versions.png" width="100%" alt="The Downloads page: for each package the version on the car, on this PC and online"></td>
</tr>
<tr>
<td align="center">A stick for the CIC</td>
<td align="center">What is on the car, on the PC and online</td>
</tr>
</table>

<a name="compatibility"></a>
## <img src="docs/images/icons/car.svg" width="28" align="top" alt=""> Does it work in my car?

| Head unit | iDrive | How it installs | The project behind it |
|---|:---:|---|---|
| **CIC High** | 3 | ![USB stick](https://img.shields.io/badge/USB%20stick-8e5cf7?style=flat-square) | [wdijahah/bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi) |
| **NBT** | 4 | ![its own installer](https://img.shields.io/badge/its%20own%20installer-2ea44f?style=flat-square) | [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp) |
| **NBT Evo** (ID4) | 4 | ![its own installer](https://img.shields.io/badge/its%20own%20installer-2ea44f?style=flat-square) | [cars-done/NBT-EVO-ID4-AACP](https://github.com/cars-done/NBT-EVO-ID4-AACP) |
| **EntryNav2 CarPlay** | EntryEvo | ![its own installer](https://img.shields.io/badge/its%20own%20installer-2ea44f?style=flat-square) | [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay) |
| **EntryNav2 Android Auto** | EntryEvo | ![by hand](https://img.shields.io/badge/by%20hand-d29922?style=flat-square) | [Jiraiya43/EntryNav2-Android-Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto) |
| NBT Evo with iDrive 5 or 6 | 5, 6 | ![no](https://img.shields.io/badge/no-cf222e?style=flat-square) | |

Whether your exact car and software version work is decided by the project behind it. Look there before you install.

> [!NOTE]
> **CIC and Android Auto:** the CIC releases 2026.12.16 and 2026.12.19-pr2 contain CarPlay only. The program tells you what
> the release you picked contains.

<a name="status"></a>
### Status

The program has automated tests, and downloading and preparing a stick were tried with the real packages.
**Nobody has reported it from Windows or from a car yet.** If you try it, [tell us how it went](../../issues/new).

<a name="install"></a>
## <img src="docs/images/icons/download.svg" width="28" align="top" alt=""> Install

> [!WARNING]
> Park the car, switch the ignition on and make sure the battery is well charged. Know who could restore the head unit if
> something goes wrong.

### Before you start

- **A Windows PC.** The original installers it starts are Windows programs.
- **Internet, once.** Press **Download for later** at home, then go to the car.
- **For NBT, NBT Evo and EntryNav2:** an ENET cable and **root access over SSH**. This program does not open SSH for you.
- **For the CIC:** a FAT32 USB stick.
- **What your head unit needs first**, such as coding: the **Install** page lists it and links to the project's instructions.

### Get the program

There is no ready-made EXE yet. [Build it yourself](#building): it is one command. Finished versions will be on the
[Releases](../../releases) page.

### NBT, NBT Evo and EntryNav2 CarPlay

**NBT (installs in-app):**

1. Enter the IP address (usually `169.254.199.99`) and root password, and press **Test SSH** to confirm you are ready.
2. Press **Dry run (check only)** first. It walks the whole install over SSH and **changes nothing** — a safe test.
3. If the dry run is clean, press **Install / Update (in-app)**. It installs into the slot not in use, so a bad update
   falls back to the old version, then offers to restart the head unit.

**NBT Evo and EntryNav2 CarPlay (open their own installer):**

1. **Choose your head unit** on the **Install** page. Not sure? Connect the ENET cable, enter the IP address and the
   root password, and press **Detect**.
2. **Press Install / Update.** The original installer is downloaded, checked and opened. Enter the IP and password there.

### EntryNav2 Android Auto

This project has no Windows installer. **Open instructions** takes you to its guide, and **Downloads** gets the
package you need for it.

<a name="cic"></a>
### CIC, with a USB stick

CarPlay and Android Auto only show up on a CIC that is coded for them, so there are two steps. One stick is enough for both, one after
the other.

| | Step 1: coding | Step 2: CarPlay / Android Auto |
|---|---|---|
| **Made by** | [EWESB Coder](https://github.com/Wozzify/EWESB-Coder-Cic) | [bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi) |
| **On the CIC screen** | **READ**, set `REMOTE_HMI` and `SVS` to *aktiv*, **WRITE** | Choose what to install |
| **Already coded?** | Skip it | Start here |

1. **Plug in a FAT32 stick** and open **CIC USB Stick**. Choose step 1 or 2. Only removable drives are listed.
2. **For step 2, set the options:** which side the driver sits on, and whether CarPlay opens by itself.
3. **Press Prepare stick**, then eject it in Windows.
4. **In the car,** wait until the CIC has fully started, then plug the stick into the glovebox.
5. **Follow the menu** on the screen. Leave the stick in until the menu closes or the CIC restarts.

| Also good to know | |
|---|---|
| **Identity files** | CarPlay needs `MFI/certificate.p7b` and `MFI/identity.pk8`, Android Auto needs `AAHU.CRT` and `AAHU.KEY`. No release contains them. The program says so if they are missing, and never deletes yours |
| **Calls and Siri** | The microphone may need more coding than step 1 offers, see the [CIC coding list](https://github.com/wdijahah/bmw-cic-mmi#required-cic-coding) |
| **Verify stick** | Compares every file with the package, using the options you have set |
| **Clear stick** | Removes the installer's files and leaves everything else |

<a name="troubleshooting"></a>
## <img src="docs/images/icons/wrench.svg" width="28" align="top" alt=""> Troubleshooting

| What happens | What to try |
|---|---|
| **"This PC is not connected to the car"** | Check both ends of the ENET cable and the ignition, then wait a minute |
| **"Nothing answers at" the IP address** | Check the ignition and the IP address. A firewall on the PC can also be the reason |
| **"SSH is closed on it"** | Open SSH on the head unit first. The project's instructions say how |
| **Not sure SSH is ready?** | Press **Test SSH** on the Install page. It only checks the port and password, and changes nothing |
| **The password is not accepted** | It has to be the head unit's root password |
| **Detect says "Unknown"** | It is not one of the supported units, or not one it knows. Do not install |
| **My stick is not listed** | Press **Refresh**. Windows has to show it as a removable drive |
| **"The CIC reads FAT32 only"** | Format the stick as FAT32. That erases it |
| **GitHub's request limit is reached** | Wait an hour. What you have already downloaded still works |
| **Windows or the antivirus warns** | The original installers are not signed. Compare the SHA-256 with the project's release page before you decide |
| **The original installer shows an error** | Ask at the project behind it, they know their installer best |

Anything else? Press **Save problem report** and [open an issue](../../issues/new) with that file. The password is not in it, but the
head unit's IP address and software versions are.

<a name="building"></a>
## <img src="docs/images/icons/code.svg" width="28" align="top" alt=""> Building it

On Windows, with Python 3.10 or newer:

```powershell
git clone https://github.com/Incoo/bmw-universal-aacp-installer
cd bmw-universal-aacp-installer
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

The EXE is then `dist\BMW-Universal-AACP-Installer.exe` (the file keeps that name; the program shows as "CarPlay & Android Auto Installer for BMW"). The script runs the tests, starts the EXE once to check it opens, and shows the SHA-256 at the end.

<details>
<summary><b>Run it from source, and where things are</b></summary>
<br>

```
pip install -r requirements.txt
python main.py
```

| | |
|---|---|
| `core/systems.py` | The head units, their projects and the release files to use |
| `core/version_checker.py` | Releases, downloads and checksums |
| `core/detector.py` | Detection over SSH, read-only |
| `core/report.py`, `core/settings.py`, `core/updates.py` | Problem report, remembered choices, update notice |
| `core/install_dispatcher.py` | Unpacks and starts the original installers |
| `core/stick_preparer.py` | CIC sticks |
| `ui/` | The window |
| `tests/` | `python -m pytest`, after `pip install -r requirements-dev.txt` |

Downloads go to `temp/<system>/` next to the program, or below `%LOCALAPPDATA%` if that folder cannot be written. The last head unit,
IP address and stick options are remembered in `%APPDATA%\BMW-Universal-AACP-Installer`, never the password. When it starts, the program
asks GitHub whether there is a newer version of it.

</details>

<a name="credits"></a>
## <img src="docs/images/icons/heart.svg" width="28" align="top" alt=""> Credits

The hard part, CarPlay and Android Auto on these head units, is the work of these people. **Thank you.**

| Project | By |
|---|---|
| [nbt-aacp](https://github.com/valinet/nbt-aacp) | valinet and contributors |
| [nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto) | JayJay3071 |
| [NBT-EVO-ID4-AACP](https://github.com/cars-done/NBT-EVO-ID4-AACP) | cars-done |
| [bmw-cic-mmi](https://github.com/wdijahah/bmw-cic-mmi) | wdijahah |
| [EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay) | oguzkarcan |
| [EntryNav2-Android-Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto) | Jiraiya43 |
| [EWESB Coder](https://github.com/Wozzify/EWESB-Coder-Cic) (CIC coding) | Wozzify, josemalm32 (JMalm) and scrypt_tokens |

This installer is by **Incoo**. The look of this page follows [valinet/nbt-aacp](https://github.com/valinet/nbt-aacp).

<a name="disclaimer"></a>
## <img src="docs/images/icons/scales.svg" width="28" align="top" alt=""> License and disclaimer

This program's own source is under the [MIT License](LICENSE).

**The released build is for noncommercial use.** It bundles valinet's NBT installer (in [`vendor/nbt-aacp`](vendor/nbt-aacp))
so it can install the NBT in-app. That code is under the **PolyForm Noncommercial License 1.0.0** and, in part, **GPL-3.0**
(see [`vendor/nbt-aacp/NOTICE.md`](vendor/nbt-aacp/NOTICE.md) and its `LICENSE` files). Bundling it makes the whole build
noncommercial, and the GPL-3.0 parts' source is the [vendored release](vendor/nbt-aacp/VENDORED.md). Everything else the app
downloads keeps its own license; several of these projects also allow noncommercial use only.

It comes without any warranty. Installing or coding can damage a head unit, affect the camera, parking aids and other functions, and
void a warranty. You are responsible for what you do to your car.

Not affiliated with or endorsed by BMW AG, MINI, Apple Inc. or Google LLC. Their names are trademarks of their owners and are used here
only to say what the program works with.
