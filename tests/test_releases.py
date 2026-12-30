import hashlib
import io
import json

import pytest

from core import version_checker as v
from core.cancel import Cancelled
from core.install_dispatcher import InstallError, prepare_installer
from core.systems import SYSTEMS


def release(tag, *names, prerelease=False, content=b"data"):
    return {"tag": tag, "url": "", "prerelease": prerelease, "assets": [
        {"name": n, "url": "https://github.com/x/" + n, "size": len(content),
         "digest": "sha256:" + hashlib.sha256(content).hexdigest()} for n in names]}


def serve(monkeypatch, content):
    monkeypatch.setattr(v.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(content))


@pytest.mark.parametrize("key, wanted, others", [       # file names of real releases
    ("nbt", "NBT-AndroidAuto-Installer-2026.12.30.210-8335a3a7-windows.zip",
     ["NBT-AndroidAuto-Installer-2026.12.30.210-8335a3a7-python.zip", "SHA256SUMS.txt"]),
    ("nbt", "NBT-AndroidAuto-Installer-2026.12.13.38-d8b581ad.exe",
     ["NBT-AndroidAuto-Installer-2026.12.13.38-d8b581ad-python.zip", "SHA256SUMS.txt"]),
    ("nbt_evo", "NBT-Evo-ID4-Installer-1.7.4-beta.exe", ["NBT-Evo-ID4-1.7.4-beta-manual.zip"]),
    ("cic", "cic_install-2026.12.16.zip", ["cic_cpl-recovery.zip", "cic_cpl-fs0.zip", "cic_cpl-2026.12.15.zip"]),
    ("cic_coding", "V2.0.2.zip", ["Source code.zip"]),
    ("entrynav2_cp", "EntryNav2-CarPlay-Installer-1.0.1-windows-amd64.exe",
     ["EntryNav2-CarPlay-Installer-1.0.1-linux-amd64.AppImage", "entrynav2-carplay-0.4.5-beta.3.tar"]),
    ("entrynav2_aa", "entrynav2-android-auto-1.2.0-rc.12-armhf.tar",
     ["entrynav2-android-auto-1.2.0-rc.12-armhf.tar.sha256"]),
])
def test_picks_the_right_file(key, wanted, others):
    assert SYSTEMS[key].pick_asset(release("1", *others, wanted))["name"] == wanted
    assert SYSTEMS[key].pick_asset(release("1", *others)) is None


def test_list_keeps_only_usable_releases(monkeypatch):
    serve(monkeypatch, json.dumps([
        {"tag_name": "new", "assets": [{"name": "cic_install-2.zip"}]},
        {"tag_name": "old", "assets": [{"name": "cic_cpl-1.zip"}]}]).encode())
    assert [r["tag"] for r in v.list_releases("cic")] == ["new"]


def test_recommended_prefers_stable():
    pre, stable = release("2", prerelease=True), release("1")
    assert v.recommended([pre, stable]) is stable
    assert v.recommended([pre]) is pre
    assert v.recommended([]) is None


def test_download_is_checked_and_remembered(monkeypatch, downloads):
    name = "NBT-Evo-ID4-Installer-1.exe"
    serve(monkeypatch, b"data")
    path = v.download_release("nbt_evo", release("v1", name))
    assert path == downloads / "nbt_evo" / name
    assert v.downloaded("nbt_evo")["tag"] == "v1"
    assert prepare_installer("nbt_evo") == path
    path.write_bytes(b"evil")
    with pytest.raises(v.DownloadError, match="changed"):
        prepare_installer("nbt_evo")


@pytest.mark.parametrize("received", [b"dat", b"DATA"])
def test_bad_download_leaves_nothing(monkeypatch, downloads, received):
    serve(monkeypatch, received)
    with pytest.raises(v.DownloadError):
        v.download_release("nbt_evo", release("v1", "NBT-Evo-ID4-Installer-1.exe"))
    assert v.downloaded("nbt_evo") is None
    assert list((downloads / "nbt_evo").iterdir()) == []


def zipped(names):
    import zipfile
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name in names:
            z.writestr(name, "x")
    return out.getvalue()


def test_installer_is_unpacked(monkeypatch):
    content = zipped(["A/NBT-AndroidAuto-Installer.exe", "A/_internal/payload/manifest.json"])
    serve(monkeypatch, content)
    v.download_release("nbt", release("v1", "NBT-AndroidAuto-Installer-1-windows.zip", content=content))
    program = prepare_installer("nbt")
    assert program.name == "NBT-AndroidAuto-Installer.exe" and program.is_file()


@pytest.mark.parametrize("name", ["../x-Installer.exe", "/x-Installer.exe", "C:/x-Installer.exe"])
def test_unsafe_zip_is_refused(monkeypatch, name):
    content = zipped([name])
    serve(monkeypatch, content)
    v.download_release("nbt", release("v1", "NBT-AndroidAuto-Installer-1-windows.zip", content=content))
    with pytest.raises(InstallError, match="Unsafe"):
        prepare_installer("nbt")


def test_old_downloads_are_removed_and_the_current_one_stays(monkeypatch, downloads):
    serve(monkeypatch, b"data")
    for tag in ("1", "2"):
        serve(monkeypatch, b"data")
        v.download_release("nbt", release(tag, f"NBT-AndroidAuto-Installer-{tag}-windows.zip"))
        unpacked = downloads / "nbt" / f"NBT-AndroidAuto-Installer-{tag}-windows"
        unpacked.mkdir()
        (unpacked / "a.exe").write_bytes(b"12345")
    assert sum(size for _, size in v.old_downloads()) == 9
    assert v.remove_old_downloads() == (9, 0)
    assert sorted(p.name for p in (downloads / "nbt").iterdir()) == [
        "NBT-AndroidAuto-Installer-2-windows", "NBT-AndroidAuto-Installer-2-windows.zip"]
    assert v.downloaded("nbt")["tag"] == "2"


def test_download_all_goes_on_after_a_problem(monkeypatch):
    good = release("v1", "NBT-Evo-ID4-Installer-1.exe")
    monkeypatch.setattr(v, "list_releases", lambda key: [good] if key == "nbt_evo" else [])
    serve(monkeypatch, b"data")
    assert len(v.download_all(log=lambda _: None)) == len(SYSTEMS) - 1
    assert v.downloaded("nbt_evo")["tag"] == "v1"


def test_cancelled_download_leaves_nothing(monkeypatch, downloads):
    def progress(done, total):
        raise Cancelled()
    serve(monkeypatch, b"data")
    with pytest.raises(Cancelled):
        v.download_release("nbt_evo", release("v1", "NBT-Evo-ID4-Installer-1.exe"), progress)
    assert list((downloads / "nbt_evo").iterdir()) == []
