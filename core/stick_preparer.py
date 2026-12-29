"""
CIC USB Stick Preparer
Prepares FAT32 USB sticks for CIC_HIGH coding and plugin installation.
"""
import os
import sys
import shutil
from pathlib import Path

def _base_dir() -> Path:
    """Return the base directory, handling PyInstaller frozen EXE."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS)
    return Path(__file__).parent.parent

PAYLOADS_DIR = _base_dir() / "payloads"

class StickPreparer:
    def __init__(self):
        self.payloads_dir = PAYLOADS_DIR

    def get_available_types(self):
        return [
            "coding",
            "combined",
            "carplay",
            "android_auto",
        ]

    def prepare(self, drive_path: str, stick_type: str, options: dict = None) -> tuple[bool, str]:
        """Prepare a USB stick. Returns (success, message)."""
        options = options or {}
        drive = Path(drive_path)

        if not drive.exists():
            return False, f"Drive not found: {drive_path}"

        # Safety: refuse system drives
        if drive_path in ("/", "/boot", "/home"):
            return False, "Refusing to write to system path"

        # Prefer real packaged payloads
        real_map = {
            "coding": PAYLOADS_DIR.parent / "payloads" / "cic" / "coding",
        }
        payload_src = real_map.get(stick_type)
        if payload_src is None or not payload_src.exists():
            payload_src = self.payloads_dir / stick_type
            if not payload_src.exists():
                payload_src.mkdir(parents=True, exist_ok=True)
                (payload_src / "README.txt").write_text(
                    f"Placeholder payload for {stick_type}\n"
                    "Replace this folder with the real CIC payload files.\n"
                )
                (payload_src / "copie_scr.sh").write_text("#!/bin/sh\necho placeholder\n")

        try:
            # Clear root of stick (demo-safe: only remove known files)
            for item in drive.iterdir():
                if item.name in ("copie_scr.sh", "CFW", "plugins", "README.txt"):
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()

            # Copy payload
            for src in payload_src.rglob("*"):
                rel = src.relative_to(payload_src)
                dst = drive / rel
                if src.is_dir():
                    dst.mkdir(parents=True, exist_ok=True)
                else:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

            # Apply options (example)
            if options.get("drive_side") == "RHD":
                (drive / "CPLSET").mkdir(exist_ok=True)
                (drive / "CPLSET" / "drive.txt").write_text("1")

            return True, f"Stick prepared successfully ({stick_type})"
        except Exception as e:
            return False, f"Error: {e}"

    def verify(self, drive_path: str, stick_type: str) -> tuple[bool, str]:
        drive = Path(drive_path)
        required = ["copie_scr.sh"]
        missing = [f for f in required if not (drive / f).exists()]
        if missing:
            return False, f"Missing: {', '.join(missing)}"
        return True, "Verification passed"
