"""
Version checker for NBT, NBT Evo ID4, and CIC releases on GitHub.
"""
import json
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional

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


def get_latest_release(owner: str, repo: str) -> Optional[dict]:
    """Query GitHub API for the latest release. Returns dict with tag_name, html_url, assets, or None."""
    url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BMW-Universal-AACP-Installer"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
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
    except Exception:
        return None


def check_all() -> dict:
    """Return status for each system: bundled, latest, up_to_date, url."""
    result = {}
    for key, info in REPOS.items():
        bundled = BUNDLED.get(key, "unknown")
        latest = get_latest_release(info["owner"], info["repo"])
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
            }
    return result
