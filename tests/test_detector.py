"""Detection against a small SSH server that, like an NBT Evo, only knows hmac-sha1."""
import socket
import threading

import paramiko
import pytest

from core import detector as d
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


def test_wrong_password(server):
    with pytest.raises(d.DetectError, match="password"):
        d.detect_head_unit("127.0.0.1", "wrong", lambda _: None)
