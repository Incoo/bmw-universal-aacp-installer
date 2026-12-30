"""
Runs valinet's NBT installer (bundled under vendor/nbt-aacp) in this process.

We do not reimplement the install. We drive the upstream installer's own `perform()` with our log callback, so the
exact, version-matched code does the work. Its code is downloaded... no: it is bundled; see vendor/nbt-aacp/VENDORED.md
and its licenses (PolyForm Noncommercial + GPL-3.0).
"""
import importlib
import sys
from argparse import Namespace
from pathlib import Path
from typing import Callable, Optional

from core.paths import app_dir, bundle_dir

_MODULE = "nbt_aa_installer"


class NbtInstallError(Exception):
    pass


def vendor_dir() -> Optional[Path]:
    """The bundled installer folder, or None if it is not present."""
    for base in (bundle_dir(), app_dir()):
        folder = base / "vendor" / "nbt-aacp"
        if (folder / f"{_MODULE}.py").is_file() and (folder / "payload" / "manifest.json").is_file():
            return folder
    return None


def available() -> bool:
    return vendor_dir() is not None


def vendored_version() -> str:
    """The version of the bundled payload (from its manifest)."""
    import json
    folder = vendor_dir()
    if folder is None:
        return "not bundled"
    try:
        return json.loads((folder / "payload" / "manifest.json").read_text(encoding="utf-8")).get("version", "?")
    except (OSError, ValueError):
        return "?"


def _load_module():
    """Import the bundled installer and point its payload lookup at the bundled payload."""
    folder = vendor_dir()
    if folder is None:
        raise NbtInstallError("The NBT installer is not bundled in this build.")
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    # a fresh import, so a later bundled version would replace an earlier one in the same run
    for name in (_MODULE, "nbt_ssh_unlock"):
        sys.modules.pop(name, None)
    try:
        module = importlib.import_module(_MODULE)
    except Exception as e:                                  # noqa: BLE001 - surface any import problem to the user
        raise NbtInstallError(f"The bundled NBT installer could not be loaded: {e}") from e
    if module.__file__ is None or Path(module.__file__).resolve().parent != folder.resolve():
        raise NbtInstallError("A different nbt_aa_installer is on the path; refusing to run the wrong one.")
    module.payload_dir = lambda folder=folder: folder / "payload"       # ignore the frozen _MEIPASS lookup
    return module


def _args(cli: str, host: str, password: str, dry_run: bool = False, slot: str = "auto", srm: bool = False) -> Namespace:
    return Namespace(cli=cli, host=host, port=None, user="root", password=password or None, key=None, root="",
                     method="ssh", force=False, dry_run=dry_run, slot=slot, srm=srm, output=None,
                     drive=None, format=False, gateway=None, state_dir=None, state_file=None)


def run_nbt(host: str, password: str, log: Callable[[str], None] = print,
            dry_run: bool = False, slot: str = "auto", srm: bool = False) -> bool:
    """Install or update over SSH. With dry_run, only read commands are sent and nothing is changed."""
    module = _load_module()
    try:
        module.perform(_args("install", host, password, dry_run, slot, srm), log)
    except module.InstallError as e:
        raise NbtInstallError(str(e)) from e
    return True


def reboot_nbt(host: str, password: str, log: Callable[[str], None] = print) -> bool:
    """Reboot the head unit over SSH, to apply a staged install."""
    module = _load_module()
    try:
        module.perform(_args("reboot", host, password), log)
    except module.InstallError as e:
        raise NbtInstallError(str(e)) from e
    return True
