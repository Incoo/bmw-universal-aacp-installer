"""The bundled NBT installer integration (core/nbt_install.py)."""
import types

import pytest

from core import nbt_install as n


def test_available_and_version():
    assert n.available() is True
    assert n.vendor_dir() is not None
    assert n.vendored_version() not in ("", "?", "not bundled")


def test_loads_the_bundled_payload():
    """The upstream module imports and its payload lookup points at the bundled payload."""
    module = n._load_module()
    manifest = module.load_manifest()                 # raises unless payload_dir was redirected correctly
    assert manifest["layout"] == "slots" and manifest["files"]
    assert module.payload_dir().name == "payload"


def test_args_are_safe_and_complete():
    a = n._args("install", "169.254.199.99", "secret", dry_run=True)
    assert a.cli == "install" and a.method == "ssh" and a.user == "root"
    assert a.dry_run is True and a.password == "secret" and a.slot == "auto"
    # every field perform() may read must exist
    for field in ("port", "key", "root", "force", "srm", "output", "drive", "format", "gateway",
                  "state_dir", "state_file"):
        assert hasattr(a, field)


def test_run_nbt_routes_to_the_upstream_perform(monkeypatch):
    calls = {}

    class FakeInstallError(Exception):
        pass

    def perform(args, log):
        calls["args"] = args
        log("doing it")

    fake = types.SimpleNamespace(perform=perform, InstallError=FakeInstallError)
    monkeypatch.setattr(n, "_load_module", lambda: fake)
    lines = []
    assert n.run_nbt("1.2.3.4", "pw", lines.append, dry_run=True) is True
    assert calls["args"].cli == "install" and calls["args"].dry_run is True
    assert "doing it" in lines
    assert n.reboot_nbt("1.2.3.4", "pw", lines.append) is True
    assert calls["args"].cli == "reboot"


def test_upstream_errors_become_nbtinstallerror(monkeypatch):
    class FakeInstallError(Exception):
        pass

    def perform(args, log):
        raise FakeInstallError("no connection")

    monkeypatch.setattr(n, "_load_module", lambda: types.SimpleNamespace(perform=perform, InstallError=FakeInstallError))
    with pytest.raises(n.NbtInstallError, match="no connection"):
        n.run_nbt("1.2.3.4", "pw", lambda _: None)


def test_dry_run_sends_no_write_commands(monkeypatch):
    """The safety property: a dry run walks the whole install but sends only read commands."""
    module = n._load_module()
    monkeypatch.setattr(module, "find_port", lambda host: 22)
    sent = []

    class FakeNbt:
        def __init__(self, host, port, user, password=None, key=None, log=print, dry_run=False):
            self.log, self.root, self.dry_run = log, "", dry_run

        def close(self):
            pass

        run = module.Nbt.run           # the real command guard and dry-run logic
        put = module.Nbt.put

        def execute(self, command, stdin, timeout, check):
            sent.append(command)
            return (0, b"QNX\nx86\n6.5.0\n", b"") if command.startswith("uname") else (0, b"", b"")

    monkeypatch.setattr(module, "Nbt", FakeNbt)

    def is_write(cmd):
        head = cmd.strip().split()[0] if cmd.strip() else ""
        return head in module.CHANGES or cmd.strip().startswith("cat >")

    logs = []
    module.perform(n._args("install", "169.254.199.99", "secret", dry_run=True), logs.append)
    assert sent and not [c for c in sent if is_write(c)]        # commands were sent, none of them writes
    assert any("staged" in line.lower() for line in logs)       # it still walked to the end
