"""
Version checker for NBT, NBT Evo ID4, and CIC releases on GitHub.
Supports listing releases and downloading assets into the installer.
"""
import json
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional, Callable

# Known GitHub repos
REPOS = {
    "nbt": {
        "owner": "valinet",
        "repo": "nbt-aacp",
        "name": "NBT (nbt-aacp)",
    },
    "nbt_evo": {
        "owner": "cars-done",
        "repo": "NBT-EVO-ID4-AACP",
        "name": "NBT Evo ID4",
    },
    "cic": {
        "owner": "wdijahah",
        "repo": "bmw-cic-mmi",
        "name": "CIC (bmw-cic-mmi)",
    },
}

# Versions bundled with this installer build (update these when packaging a new release)
BUNDLED = {
    "nbt": "2026.12.29.203-f623ed30",
    "nbt_evo": "1.7.2-beta",
    "cic": "2026.12.19-pr2",
}


def _parse_release(data: dict) -> dict:
    return {
        "tag_name": data.get("tag_name", ""),
        "name": data.get("name", ""),
        "html_url": data.get("html_url", ""),
        "published_at": data.get("published_at", ""),
        "prerelease": data.get("prerelease", False),
        "assets": [
            {"name": a.get("name"), "url": a.get("browser_download_url"), "size": a.get("size")}
            for a in data.get("assets", [])
        ],
    }


def get_latest_release(owner: str, repo: str) -> Optional[dict]:
    """Query GitHub API for the latest release."""
    url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BMW-Universal-AACP-Installer"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            return _parse_release(data)
    except Exception:
        return None


def list_releases(owner: str, repo: str, per_page: int = 15) -> list[dict]:
    """Return a list of recent releases (newest first)."""
    url = f"https://api.github.com/repos/{owner}/{repo}/releases?per_page={per_page}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BMW-Universal-AACP-Installer"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            return [_parse_release(r) for r in data if isinstance(r, dict)]
    except Exception:
        return []


def check_all() -> dict:
    """Return status for each system, including a list of available releases."""
    result = {}
    for key, info in REPOS.items():
        bundled = BUNDLED.get(key, "unknown")
        releases = list_releases(info["owner"], info["repo"])
        latest = releases[0] if releases else None
        if latest:
            tag = latest["tag_name"].lstrip("v")
            up_to_date = tag == bundled or bundled in tag or tag in bundled
            result[key] = {
                "name": info["name"],
                "bundled": bundled,
                "latest": tag,
                "up_to_date": up_to_date,
                "url": latest["html_url"],
                "prerelease": latest["prerelease"],
                "assets": latest["assets"],
                "releases": releases,
            }
        else:
            result[key] = {
                "name": info["name"],
                "bundled": bundled,
                "latest": "unavailable",
                "up_to_date": None,
                "url": f"https://github.com/{info['owner']}/{info['repo']}/releases",
                "prerelease": False,
                "assets": [],
                "releases": [],
            }
    return result


def payloads_dir() -> Path:
    """Return the payloads directory, handling PyInstaller frozen EXE."""
    import sys
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "payloads"
    return Path(__file__).parent.parent / "payloads"


def stored_version_path() -> Path:
    return payloads_dir() / "versions.json"


def load_stored_versions() -> dict:
    """Return the versions currently stored in the installer (after downloads)."""
    p = stored_version_path()
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return dict(BUNDLED)


def save_stored_version(key: str, version: str) -> None:
    data = load_stored_versions()
    data[key] = version
    p = stored_version_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def payload_download_dir(key: str) -> Path:
    d = payloads_dir() / key / "downloaded"
    d.mkdir(parents=True, exist_ok=True)
    return d


def download_asset(url: str, dest: Path, progress: Optional[Callable[[int, int], None]] = None) -> bool:
    """Download a release asset to dest. Returns True on success."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BMW-Universal-AACP-Installer"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            total = int(resp.headers.get("Content-Length", 0) or 0)
            dest.parent.mkdir(parents=True, exist_ok=True)
            downloaded = 0
            with open(dest, "wb") as f:
                while True:
                    chunk = resp.read(64 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress and total:
                        progress(downloaded, total)
        return True
    except Exception:
        return False
