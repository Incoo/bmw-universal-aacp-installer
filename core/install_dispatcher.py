"""
Install dispatcher for NBT and NBT Evo ID4.
Thin wrappers around the original installer modules.
"""
import sys
from pathlib import Path

def _base_dir() -> Path:
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS)
    return Path(__file__).parent.parent

PAYLOADS = _base_dir() / "payloads"

class InstallError(Exception):
    pass

def _add_path(p: Path):
    s = str(p)
    if s not in sys.path:
        sys.path.insert(0, s)

def check_nbt_evo(host: str, password: str, log=print) -> dict:
    """Run a check against an NBT Evo ID4 head unit."""
    src = PAYLOADS / "nbt_evo" / "installer_src"
    if not src.exists():
        raise InstallError("NBT Evo installer source not packaged")
    _add_path(src)
    try:
        import headunit
        unit = headunit.HeadUnit(host, password)
        with unit:
            info = {}
            def report(text):
                log(text)
                info["last"] = text
            headunit.check(unit, report)
            return {"ok": True, "info": info}
    except Exception as e:
        raise InstallError(str(e)) from e

def install_nbt_evo(host: str, password: str, log=print, accept=True) -> bool:
    """Install / update on NBT Evo ID4. Requires a pre-built package in the expected location."""
    src = PAYLOADS / "nbt_evo" / "installer_src"
    _add_path(src)
    try:
        import headunit
        unit = headunit.HeadUnit(host, password)
        # Package path expected by the original installer (user must have built it)
        package = src.parent.parent.parent / "out" / "installer" / "package"
        if not package.exists():
            log("No pre-built package found. Build with make_package.py first, or place package next to installer_src.")
            package = None
        with unit:
            def report(text):
                log(text)
            headunit.install(unit, report, package, accept=lambda _: accept)
        return True
    except Exception as e:
        raise InstallError(str(e)) from e

def check_nbt(host: str, password: str, log=print) -> dict:
    """Placeholder check for original NBT. Wire to nbt_aa_installer when ready."""
    log(f"NBT check against {host} (placeholder — wire to nbt_aa_installer)")
    return {"ok": True, "note": "placeholder"}

def install_nbt(host: str, password: str, log=print, **kwargs) -> bool:
    """Placeholder install for original NBT."""
    log(f"NBT install against {host} (placeholder — wire to nbt_aa_installer)")
    log("The full nbt_aa_installer.py is packaged under payloads/nbt/installer_src/")
    return False
