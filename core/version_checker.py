"""GitHub releases of the upstream projects: list, download, verify, remember."""
import hashlib
import json
import re
import shutil
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, Optional

from core.paths import downloads_dir
from core.systems import SYSTEMS

HEADERS = {"User-Agent": "BMW-Universal-AACP-Installer"}


class DownloadError(Exception):
    pass


def _parse_release(data: dict) -> dict:
    return {
        "tag": data.get("tag_name") or "",
        "url": data.get("html_url") or "",
        "prerelease": bool(data.get("prerelease")),
        "assets": [
            {
                "name": a.get("name") or "",
                "url": a.get("browser_download_url") or "",
                "size": a.get("size") or 0,
                "digest": a.get("digest") or "",
            }
            for a in data.get("assets") or []
        ],
    }


def list_releases(key: str, per_page: int = 100) -> list[dict]:
    """Releases that hold a file for this system, newest first."""
    system = SYSTEMS[key]
    url = f"https://api.github.com/repos/{system.owner}/{system.repo}/releases?per_page={per_page}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise DownloadError("GitHub's request limit is reached. Try again in an hour.") from e
        raise DownloadError(f"GitHub answered with error {e.code}.") from e
    except (OSError, ValueError) as e:
        raise DownloadError(f"No connection to GitHub ({getattr(e, 'reason', e)}).") from e
    return [r for r in map(_parse_release, data) if system.pick_asset(r)]


def recommended(releases: list[dict]) -> Optional[dict]:
    """The newest stable release, or the newest at all for projects that only publish pre-releases."""
    return next((r for r in releases if not r["prerelease"]), releases[0] if releases else None)


def check_all() -> dict:
    """{key: {"releases": [...], "error": text or None}}: one project failing does not hide the others."""
    def one(key):
        try:
            return {"releases": list_releases(key), "error": None}
        except DownloadError as e:
            return {"releases": [], "error": str(e)}

    with ThreadPoolExecutor(len(SYSTEMS)) as pool:
        return dict(zip(SYSTEMS, pool.map(one, SYSTEMS)))


# ---------------------------------------------------------------------------------------------------------------------
# What is downloaded. versions.json: {key: {"tag", "file", "sha256"}}
def _state_file() -> Path:
    return downloads_dir() / "versions.json"


def _load_state() -> dict:
    try:
        data = json.loads(_state_file().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def downloaded(key: str) -> Optional[dict]:
    """{"tag", "path", "sha256"} of the downloaded release, None if there is none."""
    entry = _load_state().get(key)
    if not isinstance(entry, dict) or not {"tag", "file", "sha256"} <= entry.keys():
        return None
    path = downloads_dir() / key / Path(entry["file"]).name
    return {"tag": entry["tag"], "path": path, "sha256": entry["sha256"]} if path.is_file() else None


def verified_file(key: str) -> Path:
    """The downloaded file, after checking that it is still the one that was downloaded."""
    entry = downloaded(key)
    if entry is None:
        raise DownloadError(f"Nothing is downloaded for {SYSTEMS[key].label} yet.")
    if sha256_of(entry["path"]) != entry["sha256"]:
        raise DownloadError(f"{entry['path'].name} has changed since it was downloaded. Download it again.")
    return entry["path"]


def download_release(key: str, release: dict, progress: Optional[Callable[[int, int], None]] = None,
                     log: Callable[[str], None] = print) -> Path:
    """Download the release's file to temp/<system>/, compare its SHA-256 with GitHub's, and remember it."""
    asset = SYSTEMS[key].pick_asset(release)
    if asset is None:
        raise DownloadError(f"{release['tag']} has no file for {SYSTEMS[key].label}.")
    if not asset["url"].startswith("https://github.com/"):
        raise DownloadError("Unexpected download address: " + asset["url"])
    if not re.fullmatch(r"[\w.+-]+", asset["name"]):
        raise DownloadError("Unexpected file name: " + asset["name"])

    folder = downloads_dir() / key
    folder.mkdir(parents=True, exist_ok=True)
    dest, part = folder / asset["name"], folder / (asset["name"] + ".part")
    digest, got = hashlib.sha256(), 0
    try:
        with urllib.request.urlopen(urllib.request.Request(asset["url"], headers=HEADERS), timeout=30) as resp, \
                open(part, "wb") as f:
            while chunk := resp.read(64 * 1024):
                f.write(chunk)
                digest.update(chunk)
                got += len(chunk)
                if progress:
                    progress(got, asset["size"])
        if asset["size"] and got != asset["size"]:
            raise DownloadError(f"The download is incomplete ({got} of {asset['size']} bytes).")
        if asset["digest"]:
            if asset["digest"].lower() != "sha256:" + digest.hexdigest():
                raise DownloadError("The SHA-256 differs from the one on GitHub. The file was deleted.")
            log("SHA-256 matches GitHub's.")
        else:
            log("Warning: GitHub has no SHA-256 for this file, so it could not be checked.")
        part.replace(dest)
    except OSError as e:
        raise DownloadError(f"Download failed: {getattr(e, 'reason', e)}") from e
    finally:
        part.unlink(missing_ok=True)

    state = _load_state()
    state[key] = {"tag": release["tag"], "file": asset["name"], "sha256": digest.hexdigest()}
    _state_file().write_text(json.dumps(state, indent=2), encoding="utf-8")
    return dest


def ensure_downloaded(key: str, progress=None, log: Callable[[str], None] = print) -> Path:
    """The verified download; fetches the recommended release if there is none."""
    if downloaded(key) is None:
        release = recommended(list_releases(key))
        if release is None:
            raise DownloadError(f"No release with a file for {SYSTEMS[key].label} was found.")
        log(f"Downloading {SYSTEMS[key].label} {release['tag']}…")
        download_release(key, release, progress, log)
    return verified_file(key)


def download_all(progress=None, log: Callable[[str], None] = print) -> list[str]:
    """The recommended release for every system, to have them without internet. Returns what did not work."""
    problems, targets = [], []
    for key, info in check_all().items():
        label, release = SYSTEMS[key].label, recommended(info["releases"])
        if release is None:
            problems.append(f"{label}: {info['error'] or 'no release'}")
        elif (entry := downloaded(key)) and entry["tag"] == release["tag"]:
            log(f"{label} {release['tag']} is already here.")
        else:
            targets.append((key, release))

    total = len(targets)
    for index, (key, release) in enumerate(targets, 1):
        label = SYSTEMS[key].label
        log(f"Downloading {label} {release['tag']}  ({index} of {total})")
        note = f"{index} of {total}  \u00b7  {label}"

        def file_progress(done, whole, note=note):
            if progress:
                progress(done, whole, note)

        try:
            download_release(key, release, file_progress, log)
        except DownloadError as e:
            problems.append(f"{label}: {e}")
    return problems


# ---------------------------------------------------------------------------------------------------------------------
def _size(path: Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) if path.is_dir() else path.stat().st_size


def old_downloads() -> list[tuple[Path, int]]:
    """Files and unpacked folders of earlier versions, with their size. The current download is never in it."""
    found = []
    for key in SYSTEMS:
        folder, entry = downloads_dir() / key, downloaded(key)
        keep = {entry["path"], entry["path"].with_suffix("")} if entry else set()
        if folder.is_dir():
            found += [(path, _size(path)) for path in sorted(folder.iterdir()) if path not in keep]
    return found


def remove_old_downloads() -> tuple[int, int]:
    """(bytes freed, entries that could not be removed, for example because an installer is still open)"""
    freed = failed = 0
    for path, size in old_downloads():
        try:
            shutil.rmtree(path) if path.is_dir() else path.unlink()
            freed += size
        except OSError:
            failed += 1
    return freed, failed
