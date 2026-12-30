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
    guide: str          # the project's own instructions, below its url
    needs: tuple        # before installing, from those instructions
    head_unit: bool = True      # False: an addition to another one, not a choice on the Install page
    native: bool = False        # True: this app can install it itself (bundled installer)

    @property
    def url(self) -> str:
        return f"https://github.com/{self.owner}/{self.repo}"

    @property
    def guide_url(self) -> str:
        return self.url + self.guide

    def pick_asset(self, release: dict):
        """The release's file for this system, None if the release has none."""
        for asset in release["assets"]:
            if re.fullmatch(self.asset, asset["name"], re.IGNORECASE):
                return asset
        return None


SYSTEMS = {s.key: s for s in (
    System("nbt", "NBT (iDrive 4)", "valinet", "nbt-aacp", LAUNCH,
           r"NBT-AndroidAuto-Installer-.+(-windows\.zip|\.exe)",        # .exe: up to 2026.12.29.199
           "#install",
           ("The original NBT, not an NBT Evo",
            "REMOTE_HMI active in the coding, or tick \"Install with SRM\" in the installer",
            "ENET cable and root access over SSH (press Test SSH first)"),
           native=True),
    System("nbt_evo", "NBT Evo (iDrive 4)", "cars-done", "NBT-EVO-ID4-AACP", LAUNCH,
           r"NBT-Evo-ID4-Installer-.+\.exe",
           "/blob/main/INSTALL.md",
           ("An NBT Evo with iDrive 4, not 5 or 6",
            "ENET cable and root access over SSH")),
    System("cic", "CIC High (iDrive 3)", "wdijahah", "bmw-cic-mmi", STICK,
           r"cic_install-.+\.zip",
           "#required-cic-coding",
           ("A CIC High with REMOTE_HMI and SVS coded: the CIC USB Stick page makes a coding stick",
            "A FAT32 USB stick",
            "The identity files for CarPlay (MFI) or Android Auto (AAHU)")),
    System("cic_coding", "CIC coding (EWESB Coder)", "Wozzify", "EWESB-Coder-Cic", STICK,
           r"V\d.*\.zip",
           "#usage",
           ("A CIC High", "A FAT32 USB stick"),
           head_unit=False),
    System("entrynav2_cp", "EntryNav2 CarPlay", "oguzkarcan", "EntryNav2-CarPlay", LAUNCH,
           r"EntryNav2-CarPlay-Installer-.+-windows-amd64\.exe",
           "#installation",
           ("An EntryNav2 (HU_ENTRYNAV2)",
            "ENET cable and root access over SSH",
            "Most of this installer is not tested in a car yet, says the project")),
    System("entrynav2_aa", "EntryNav2 Android Auto", "Jiraiya43", "EntryNav2-Android-Auto", GUIDE,
           r"entry.*-armhf\.tar",
           "/blob/main/docs/INSTALLATION.md",
           ("An EntryNav2 and its root password",
            "ENET cable and an SSH program on the PC",
            "Step 2 of the instructions checks the car without writing anything")),
)}
