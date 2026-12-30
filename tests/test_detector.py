"""Detection against a small SSH server that, like an NBT Evo, only knows hmac-sha1."""
import socket
import threading
import time

import paramiko
import pytest

from core import detector as d
from core.cancel import Cancelled
from core.detector import HeadUnit

EVO = {"uname -s": "QNX", f"[ -d {d.EVO}/fs/sda0 ]": "", f"[ -d {d.EVO}/fs/sda0/opt/hmi/ID4 ]": "",
       f"cat {d.EVO_PLUGINS}/NbtAad4/VERSION": "1.7.4-beta\n"}
NBT = {"uname -s": "QNX", "[ -x /opt/mm/bin/NmeCmdLine ]": "", "[ -d /var/opt/hmi/data/rw ]": "",
       f"cat {d.NBT_RT}/slot": "b\n", f"cat {d.NBT_RT}/slot-b/version": "2026.12.30\n"}


def runner(answers):
    return lambda command: (0, answers[command]) if command in answers else (1, "")


@pytest.mark.parametrize("answers, unit, version", [
    (EVO, HeadUnit.NBT_EVO_ID4, "1.7.4-beta"),
    (NBT, HeadUnit.NBT, "2026.12.30"),
    ({"uname -s": "QNX", f"[ -d {d.EVO}/fs/sda0 ]": ""}, HeadUnit.NBT_EVO_OTHER, None),
    ({"uname -s": "Linux", "[ -d /opt/hmi/data/ro/Plugins ]": ""}, HeadUnit.ENTRYNAV2, None),
    ({"uname -s": "Linux"}, HeadUnit.UNKNOWN, None),
    ({}, HeadUnit.UNKNOWN, None),
])
def test_identify(answers, unit, version):
    assert d.identify(runner(answers)) == d.Detection(unit, version)


class Server(paramiko.ServerInterface):
    def check_auth_password(self, user, password):
        return paramiko.AUTH_SUCCESSFUL if (user, password) == ("root", "right") else paramiko.AUTH_FAILED

    def check_channel_request(self, kind, number):
        return paramiko.OPEN_SUCCEEDED

    def check_channel_exec_request(self, channel, command):
        def answer():
            status, text = runner(EVO)(command.decode())
            channel.sendall(text.encode())
            channel.send_exit_status(status)
            channel.close()
        threading.Timer(0.02, answer).start()
        return True


@pytest.fixture
def server(monkeypatch):
    listener = socket.create_server(("127.0.0.1", 0))
    key, transports = paramiko.RSAKey.generate(2048), []

    def serve():
        while True:
            try:
                connection, _ = listener.accept()
            except OSError:
                return
            transport = paramiko.Transport(connection)
            transports.append(transport)
            transport._preferred_macs = ("hmac-sha1",)
            transport.add_server_key(key)
            try:
                transport.start_server(server=Server())
            except (paramiko.SSHException, EOFError):
                pass            # the port check connects and leaves

    threading.Thread(target=serve, daemon=True).start()
    monkeypatch.setattr(d, "SSH_PORTS", (listener.getsockname()[1],))
    yield
    listener.close()
    for transport in transports:
        transport.close()


def test_over_ssh(server):
    assert d.detect_head_unit("127.0.0.1", "right", lambda _: None).unit is HeadUnit.NBT_EVO_ID4


def test_reports_what_it_looked_at():
    facts = d.identify(runner(NBT)).facts
    assert facts[0].startswith("Result: NBT") and "uname -s -> 0 QNX" in facts


def test_not_an_ip_address():
    with pytest.raises(d.DetectError, match="not an IP address"):
        d.detect_head_unit("my car", "x")


def test_ssh_closed(monkeypatch):
    with socket.create_server(("127.0.0.1", 0)) as free:
        port = free.getsockname()[1]
    monkeypatch.setattr(d, "SSH_PORTS", (port,))
    with pytest.raises(d.DetectError, match="SSH is closed"):
        d.detect_head_unit("127.0.0.1", "x")


@pytest.mark.parametrize("local, text", [(None, "not connected to the car"), ("192.168.1.5", "not connected to the car"),
                                         ("169.254.3.4", "nothing answers")])
def test_cable_or_address(monkeypatch, local, text):
    monkeypatch.setattr(d, "_local_address", lambda host: local)
    assert text in d._why_not("169.254.199.99", refused=False)


def test_cancel_ends_a_silent_connection(monkeypatch):
    """A device that accepts the connection and then says nothing."""
    with socket.create_server(("127.0.0.1", 0)) as silent:
        monkeypatch.setattr(d, "SSH_PORTS", (silent.getsockname()[1],))
        cancel = d.Cancel()
        threading.Timer(0.5, cancel.set).start()
        begin = time.monotonic()
        with pytest.raises(Cancelled):
            d.detect_head_unit("127.0.0.1", "x", lambda _: None, cancel)
        assert time.monotonic() - begin < 5


def test_wrong_password(server):
    with pytest.raises(d.DetectError, match="password"):
        d.detect_head_unit("127.0.0.1", "wrong", lambda _: None)


def test_ssh_test_passes(server):
    status = d.ssh_test("127.0.0.1", "right", lambda _: None)
    assert status.ready and status.reachable and status.authenticated
    assert "Password accepted: yes" in status.facts


def test_ssh_test_wrong_password(server):
    status = d.ssh_test("127.0.0.1", "wrong", lambda _: None)
    assert status.reachable and not status.authenticated and not status.ready
    assert "password" in status.message.lower()


def test_ssh_test_not_reachable(monkeypatch):
    with socket.create_server(("127.0.0.1", 0)) as free:
        port = free.getsockname()[1]
    monkeypatch.setattr(d, "SSH_PORTS", (port,))
    status = d.ssh_test("127.0.0.1", "x", lambda _: None)
    assert not status.reachable and status.port is None and not status.ready
