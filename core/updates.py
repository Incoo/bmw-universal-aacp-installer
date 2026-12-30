"""Is there a newer version of this program?"""
import json
import re
import urllib.request
from typing import Optional

from core.version import INSTALLER_URL, VERSION
from core.version_checker import HEADERS


def _numbers(version: str) -> tuple:
    found = re.fullmatch(r"v?(\d+(?:\.\d+)*)", version)
    return tuple(int(n) for n in found.group(1).split(".")) if found else ()


def newer_version(current: str = VERSION) -> Optional[dict]:
    """{"tag", "url"} of a newer stable release. None if there is none, and also without internet."""
    url = INSTALLER_URL.replace("https://github.com/", "https://api.github.com/repos/") + "/releases/latest"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=5) as resp:
            tag = str(json.loads(resp.read().decode("utf-8")).get("tag_name"))
    except (OSError, ValueError, AttributeError):
        return None
    if _numbers(tag) <= _numbers(current):
        return None
    return {"tag": tag, "url": f"{INSTALLER_URL}/releases/tag/{tag}"}
