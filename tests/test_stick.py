import zipfile
from pathlib import Path

import pytest

from core import stick_preparer as s

FILES = {"copie_scr.sh": b"script", "INSTMENU/instmenu": b"menu", "CPL/a.so": b"cpl",
         "CPLSET/switches.list": b"maxfps.txt\nautostart.off\n", "CPLSET/drive.txt": b"0\n"}


def test_write_verify_clear_keeps_the_users_files(tmp_path):
    (tmp_path / "MFI").mkdir()
    (tmp_path / "MFI" / "identity.pk8").write_bytes(b"key")
    (tmp_path / "song.mp3").write_bytes(b"la")
    (tmp_path / "AAP").mkdir()
    (tmp_path / "AAP" / "old").write_bytes(b"old")
    s.write(tmp_path, FILES)
    assert s.verify(tmp_path, FILES) == []
    assert not (tmp_path / "AAP").exists()
    (tmp_path / "CPL" / "a.so").write_bytes(b"cpx")
    (tmp_path / "INSTMENU" / "instmenu").unlink()
    assert s.verify(tmp_path, FILES) == ["CPL/a.so", "INSTMENU/instmenu"]
    s.clear(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["MFI", "song.mp3"]


def test_script_is_written_last(tmp_path, monkeypatch):
    """A stick pulled out halfway must not run in the car."""
    s.write(tmp_path, FILES)
    calls = []

    def stop(done, total):
        calls.append((tmp_path / "copie_scr.sh").exists())

    s.write(tmp_path, FILES, stop)
    assert calls == [False] * (len(FILES) - 1) + [True]


@pytest.mark.parametrize("right, auto, drive, off", [(True, True, b"1\n", False), (False, False, b"0\n", True)])
def test_options(right, auto, drive, off):
    files = s.apply_options(FILES, right, auto)
    assert files["CPLSET/drive.txt"] == drive
    assert ("CPLSET/autostart.off" in files) is off
    assert "autostart.off" in files["CPLSET/switches.list"].decode().split()
    assert "maxfps.txt" in files["CPLSET/switches.list"].decode().split()


def package(monkeypatch, tmp_path, files):
    path = tmp_path / "package.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    monkeypatch.setattr(s, "verified_file", lambda key: path)


@pytest.mark.parametrize("folder", ["", "stick/usb/"])
def test_coding_package(monkeypatch, tmp_path, folder):
    package(monkeypatch, tmp_path, {folder + "copie_scr.sh": b"\xc0^fh", folder + "CFW/codingmenu": b"elf",
                                    folder + "CFW/coding_menu": b"", "__MACOSX/._CFW": b"x", folder + "CFW/._a": b"x"})
    files = s.load_package(s.CODING)
    assert sorted(files) == ["CFW/coding_menu", "CFW/codingmenu", "copie_scr.sh"]
    assert s.notes(tmp_path, files) == []


@pytest.mark.parametrize("files, why", [({"CFW/a": b"x"}, "has no"), ({"copie_scr.sh": b""}, "has no"),
                                        ({"copie_scr.sh": b"#!/bin/ksh"}, "not encoded")])
def test_a_script_the_cic_cannot_run_is_refused(monkeypatch, tmp_path, files, why):
    package(monkeypatch, tmp_path, files)
    with pytest.raises(s.StickError, match=why):
        s.load_package(s.CODING)


def test_drive_is_checked_again(monkeypatch):
    stick = s.Drive(Path("/media/x"), "BMW", "FAT32", 10)
    monkeypatch.setattr(s, "list_drives", lambda: [stick])
    s.check_drive(stick)
    for now, why in (([], "removable"), ([s.Drive(stick.root, "OTHER", "FAT32", 99)], "changed")):
        monkeypatch.setattr(s, "list_drives", lambda now=now: now)
        with pytest.raises(s.StickError, match=why):
            s.check_drive(stick)
    ntfs = s.Drive(stick.root, "BMW", "NTFS", 10)
    monkeypatch.setattr(s, "list_drives", lambda: [ntfs])
    with pytest.raises(s.StickError, match="FAT32"):
        s.check_drive(ntfs)


def test_notes(tmp_path):
    text = " ".join(s.notes(tmp_path, FILES))
    assert "does not contain Android Auto" in text and "MFI" in text and "AAHU" not in text
