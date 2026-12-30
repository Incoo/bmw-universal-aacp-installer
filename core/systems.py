"""The supported head units: where each payload comes from and how it gets into the car."""
import re
from dataclasses import dataclass

LAUNCH = "launch"   # upstream publishes its own Windows installer: download it, check it, start it
STICK = "stick"     # the CIC installs from a USB stick
GUIDE = "guide"     # upstream describes a manual procedure only


@dataclass(frozen=True)
class System:
    key: str
    label: str
    owner: str
    repo: str
    method: str
    asset: str          # pattern for the release file this program uses

    @property
    def url(self) -> str:
        return f"https://github.com/{self.owner}/{self.repo}"

    def pick_asset(self, release: dict):
        """The release's file for this system, None if the release has none."""
        for asset in release["assets"]:
            if re.fullmatch(self.asset, asset["name"], re.IGNORECASE):
                return asset
        return None


SYSTEMS = {s.key: s for s in (
    System("nbt", "NBT", "valinet", "nbt-aacp", LAUNCH,
           r"NBT-AndroidAuto-Installer-.+(-windows\.zip|\.exe)"),       # .exe: up to 2026.12.29.199
    System("nbt_evo", "NBT Evo ID4", "cars-done", "NBT-EVO-ID4-AACP", LAUNCH,
           r"NBT-Evo-ID4-Installer-.+\.exe"),
    System("cic", "CIC_HIGH", "wdijahah", "bmw-cic-mmi", STICK,
           r"cic_install-.+\.zip"),
    System("entrynav2_cp", "EntryNav2 CarPlay", "oguzkarcan", "EntryNav2-CarPlay", LAUNCH,
           r"EntryNav2-CarPlay-Installer-.+-windows-amd64\.exe"),
    System("entrynav2_aa", "EntryNav2 Android Auto", "Jiraiya43", "EntryNav2-Android-Auto", GUIDE,
           r"entry.*-armhf\.tar"),
)}
