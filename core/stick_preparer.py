"""
Prepares FAT32 USB sticks for the CIC_HIGH.

copie_scr.sh is run by the CIC as root and is encoded: only a real package may ever be written, never a placeholder.
"""
import os
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from core.install_dispatcher import InstallError, safe_names
from core.paths import app_dir, bundle_dir
from core.version_checker import verified_file

SCRIPT = "copie_scr.sh"
# Everything a package of ours puts in the stick's root. Certificates (AAHU.*, MFI) and reports are the user's.
OWNED = (SCRIPT, "CFW", "INSTMENU", "CPL", "AAP", "CPLSET", "ICONS")
MENU, CODING = "menu", "coding"


class StickError(Exception):
    pass


@dataclass(frozen=True)
class Drive:
    root: Path
    label: str
    fs: str
    size: int

    def __str__(self) -> str:
        return f"{self.root}  {self.label or 'no name'}  ({self.fs}, {self.size / 1024 ** 3:.0f} GB)"


def _windows_drives() -> list[Drive]:
    import ctypes
    k32 = ctypes.windll.kernel32
    k32.SetErrorMode(1)             # an empty card reader: no "insert a disk" window
    drives, mask = [], k32.GetLogicalDrives()
    for i in range(26):
        root = f"{chr(65 + i)}:\\"
        if not mask >> i & 1 or k32.GetDriveTypeW(root) != 2:       # 2: DRIVE_REMOVABLE
            continue
        label, fs = ctypes.create_unicode_buffer(261), ctypes.create_unicode_buffer(261)
        if not k32.GetVolumeInformationW(root, label, 261, None, None, None, fs, 261):
            continue
        size = ctypes.c_ulonglong()
        k32.GetDiskFreeSpaceExW(root, None, ctypes.byref(size), None)
        drives.append(Drive(Path(root), label.value, fs.value.upper(), size.value))
    return drives


def _linux_drives() -> list[Drive]:
    """For development. vfat below the folders where desktops mount sticks."""
    drives = []
    try:
        lines = Path("/proc/mounts").read_text().splitlines()
    except OSError:
        return []
    for line in lines:
        _, where, fs = line.split()[:3]
        where = where.replace("\\040", " ")
        if where.startswith(("/media/", "/run/media/", "/mnt/")) and fs in ("vfat", "exfat"):
            drives.append(Drive(Path(where), Path(where).name, "FAT32" if fs == "vfat" else "EXFAT",
                                shutil.disk_usage(where).total))
    return drives


def list_drives() -> list[Drive]:
    """The removable drives in this PC."""
    return _windows_drives() if os.name == "nt" else _linux_drives()


def coding_folder() -> Optional[Path]:
    """The EWESB coding files, which are not distributed with this program."""
    for base in (app_dir(), bundle_dir()):
        folder = base / "payloads" / "cic" / "coding"
        if (folder / SCRIPT).is_file():
            return folder
    return None


def load_package(stick_type: str) -> dict[str, bytes]:
    """{path on the stick: content}"""
    if stick_type == CODING:
        folder = coding_folder()
        if folder is None:
            raise StickError(f"The EWESB coding files are missing. Put {SCRIPT} and CFW into "
                             f"{app_dir() / 'payloads' / 'cic' / 'coding'}")
        files = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    else:
        try:
            with zipfile.ZipFile(verified_file("cic")) as archive:
                files = {name: archive.read(name) for name in safe_names(archive)}
        except (zipfile.BadZipFile, InstallError) as e:
            raise StickError(f"The CIC package cannot be read: {e}") from e
        # some zips hold the stick's content in a folder
        scripts = [n for n in files if n.split("/")[-1] == SCRIPT]
        base = min(scripts, key=len)[:-len(SCRIPT)] if scripts else ""
        files = {n[len(base):]: data for n, data in files.items() if n.startswith(base)}
    if not files.get(SCRIPT):
        raise StickError(f"The package has no {SCRIPT}. Nothing was written.")
    return files


def apply_options(files: dict[str, bytes], right_hand_drive: bool, auto_open: bool) -> dict[str, bytes]:
    """CarPlay's settings on the stick (bmw-cic-mmi, cpl/README.md, "Settings on the stick")."""
    files = dict(files)
    files["CPLSET/drive.txt"] = b"1\n" if right_hand_drive else b"0\n"
    files.pop("CPLSET/autostart.off", None)
    if not auto_open:
        files["CPLSET/autostart.off"] = b""
    # only files named here follow the stick both ways; without it autostart.off is ignored
    listed = files.get("CPLSET/switches.list", b"").decode("ascii", "replace").split()
    if "autostart.off" not in listed:
        files["CPLSET/switches.list"] = "\n".join(listed + ["autostart.off", ""]).encode("ascii", "replace")
    return files


def check_drive(drive: Drive) -> None:
    """Look again right before writing: the stick may have been swapped since the list was made."""
    now = next((d for d in list_drives() if d.root == drive.root), None)
    if now is None:
        raise StickError(f"{drive.root} is not a removable drive, or it was unplugged.")
    if now != drive:
        raise StickError(f"The stick in {drive.root} has changed. Press Refresh and choose it again.")
    if now.fs != "FAT32":
        raise StickError(f"{drive.root} is {now.fs}. The CIC reads FAT32 only: format the stick as FAT32 first.")


def clear(root: Path) -> list[str]:
    """Remove this program's files from the stick. Everything else stays."""
    owned, removed = {n.lower() for n in OWNED}, []
    # the script first: a stick without it does nothing in the car
    for item in sorted(root.iterdir(), key=lambda p: p.name.lower() != SCRIPT):
        if item.name.lower() in owned:
            shutil.rmtree(item) if item.is_dir() else item.unlink()
            removed.append(item.name)
    return removed


def write(root: Path, files: dict[str, bytes], progress: Optional[Callable[[int, int], None]] = None) -> None:
    """Replace our files on the stick. The script goes last, so a half-written stick never runs in the car."""
    clear(root)
    order = sorted(files, key=lambda n: (n == SCRIPT, n))
    for done, name in enumerate(order, 1):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as f:
            f.write(files[name])
            f.flush()
            os.fsync(f.fileno())
        if progress:
            progress(done, len(order))


def verify(root: Path, files: dict[str, bytes]) -> list[str]:
    """The names that are missing on the stick or differ from the package."""
    def same(name: str) -> bool:
        try:
            return (root / name).read_bytes() == files[name]
        except OSError:
            return False
    return [name for name in sorted(files) if not same(name)]


def notes(root: Path, files: dict[str, bytes]) -> list[str]:
    """What the user should know: a plugin the release lacks, and files that are not part of any release."""
    notes = []
    if any(n.startswith("INSTMENU/") for n in files):
        lacks = [name for name, folder in (("CarPlay", "CPL/"), ("Android Auto", "AAP/"))
                 if not any(n.startswith(folder) for n in files)]
        if lacks:
            notes.append(f"This CIC release does not contain {' or '.join(lacks)}, so the menu in the car "
                         "will not offer it.")
    if any(n.startswith("AAP/") for n in files) and not all((root / n).is_file() for n in ("AAHU.CRT", "AAHU.KEY")):
        notes.append("Android Auto: AAHU.CRT and AAHU.KEY are not on the stick. "
                     "It will not connect unless they are already in the CIC.")
    if any(n.startswith("CPL/") for n in files) and not all(
            (root / "MFI" / n).is_file() for n in ("certificate.p7b", "identity.pk8")):
        notes.append("CarPlay: MFI/certificate.p7b and MFI/identity.pk8 are not on the stick. "
                     "It will not connect unless they are already in the CIC.")
    return notes
