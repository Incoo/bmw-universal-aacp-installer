"""
Starts the upstream project's own Windows installer.

This program does not write to the head unit itself. The upstream installers check the exact unit and software, read
every file back and know how to undo; a second implementation here would have to follow each of their releases.
"""
import os
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath

from core.version_checker import verified_file


class InstallError(Exception):
    pass


def safe_names(archive: zipfile.ZipFile) -> list[str]:
    """The archive's file names, refusing any that would land outside the target folder."""
    names = [i.filename for i in archive.infolist() if not i.is_dir()]
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
            raise InstallError("Unsafe path in the package: " + name)
    return names


def prepare_installer(key: str) -> Path:
    """The upstream installer's EXE, unpacked if it came as a zip."""
    package = verified_file(key)
    if package.suffix.lower() == ".exe":
        return package
    target = package.with_suffix("")
    if target.exists():
        shutil.rmtree(target)       # always from the verified zip, never an older unpacked copy
    try:
        with zipfile.ZipFile(package) as archive:
            names = safe_names(archive)
            archive.extractall(target)
    except (zipfile.BadZipFile, OSError) as e:
        raise InstallError(f"{package.name} could not be unpacked: {e}") from e
    programs = [n for n in names if n.lower().endswith("installer.exe")]
    if len(programs) != 1:
        raise InstallError(f"No installer program found in {package.name}.")
    return target / programs[0]


def launch(program: Path) -> None:
    if os.name != "nt":
        raise InstallError(f"The upstream installer runs on Windows only. It is here: {program}")
    frozen = getattr(sys, "frozen", False)
    if frozen:
        # The upstream installers are PyInstaller programs too: they must not inherit this one's unpacked libraries
        import ctypes
        os.environ["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    try:
        os.startfile(program, cwd=str(program.parent))
    except OSError as e:
        raise InstallError(f"Windows did not start {program.name}: {e}") from e
    finally:
        if frozen:
            os.environ.pop("PYINSTALLER_RESET_ENVIRONMENT", None)
            ctypes.windll.kernel32.SetDllDirectoryW(sys._MEIPASS)
