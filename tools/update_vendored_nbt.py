#!/usr/bin/env python3
"""Replace vendor/nbt-aacp with a chosen valinet/nbt-aacp release. Run: python tools/update_vendored_nbt.py <tag>"""
import hashlib
import io
import json
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = "valinet/nbt-aacp"
ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "nbt-aacp"
HEADERS = {"User-Agent": "bmw-universal-aacp-installer-vendor-update"}


def main(tag: str) -> None:
    api = f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"
    with urllib.request.urlopen(urllib.request.Request(api, headers=HEADERS), timeout=30) as r:
        release = json.load(r)
    asset = next((a for a in release["assets"] if a["name"].endswith("-python.zip")), None)
    if asset is None:
        sys.exit(f"{tag} has no -python.zip asset")
    print(f"Downloading {asset['name']} ({asset['size']} bytes)…")
    with urllib.request.urlopen(urllib.request.Request(asset["browser_download_url"], headers=HEADERS), timeout=120) as r:
        data = r.read()
    got = "sha256:" + hashlib.sha256(data).hexdigest()
    if asset.get("digest") and asset["digest"] != got:
        sys.exit(f"SHA-256 mismatch: GitHub says {asset['digest']}, got {got}")
    print(f"SHA-256 {got}")

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = [n for n in z.namelist() if ".." not in n and not n.startswith("/")]
        inner = names[0].split("/")[0] + "/"
        if VENDOR.exists():
            # keep the license/notice files; they travel with the code
            for keep in ("LICENSE", "LICENSE-GPL-3.0.txt", "NOTICE.md", "NOTICE-ssh-unlock.md"):
                (VENDOR / keep).exists() or None
        shutil.rmtree(VENDOR, ignore_errors=True)
        VENDOR.mkdir(parents=True)
        for name in names:
            rel = name[len(inner):]
            if not rel:
                continue
            target = VENDOR / rel
            if name.endswith("/"):
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(name))
    print(f"Replaced {VENDOR} with {tag}. Now re-add the license/notice files and update VENDORED.md.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python tools/update_vendored_nbt.py <tag>")
    main(sys.argv[1])
