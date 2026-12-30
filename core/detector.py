"""
Head unit detection over ENET/SSH. Only reads: nothing here changes a file on the head unit.
The paths are the ones the upstream installers check before they install.
"""
import errno
import ipaddress
import selectors
import socket
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional

from core.cancel import Cancel

DEFAULT_HOST = "169.254.199.99"
SSH_PORTS = (22, 31, 8000)      # 31 and 8000: NBTs opened with other tools (nbt-aacp)
EVO = "/net/hu-omap"            # an NBT Evo's second processor, seen from the first
EVO_PLUGINS = EVO + "/fs/sda1/opt/hmi/data/ID4/Plugins"
NBT_RT = "/var/opt/hmi/data/rw/NbtAndroidAutoRT"


class HeadUnit(Enum):
    NBT = "NBT (iDrive 4)"
    NBT_EVO_ID4 = "NBT Evo (iDrive 4)"
    NBT_EVO_OTHER = "NBT Evo without iDrive 4"
    ENTRYNAV2 = "EntryNav2"
    UNKNOWN = "Unknown"


@dataclass
class Detection:
    unit: HeadUnit
    installed: Optional[str] = None     # version of the CarPlay / Android Auto software on it
    facts: list = field(default_factory=list, compare=False)        # what was looked at, for the problem report


@dataclass
class SshStatus:
    reachable: bool             # a device answers at the host at all
    port: Optional[int]         # the SSH port that answered, None if none did
    authenticated: bool         # the root password worked
    message: str                # one line to show the user
    facts: list = field(default_factory=list)
    ready: bool = False         # reachable, a port answered, and the password worked


class DetectError(Exception):
    pass


def identify(run: Callable[[str], tuple[int, str]]) -> Detection:
    """Tell the head unit from read-only commands. run(command) returns (exit status, output)."""
    facts, really_run = [], run

    def run(command: str) -> tuple[int, str]:
        status, text = really_run(command)
        facts.append(f"{command} -> {status} {text.strip()[:200]}".rstrip())
        return status, text

    run("uname -a")
    found = _identify(run)
    found.facts = [f"Result: {found.unit.value}, installed: {found.installed or '-'}", *facts]
    return found


def _identify(run: Callable[[str], tuple[int, str]]) -> Detection:
    def yes(command: str) -> bool:
        return run(command)[0] == 0

    def read(path: str) -> Optional[str]:
        status, text = run(f"cat {path}")
        return text.strip() or None if status == 0 else None

    system = run("uname -s")[1].strip()
    if system == "QNX":
        if yes(f"[ -d {EVO}/fs/sda0 ]"):
            if yes(f"[ -d {EVO}/fs/sda0/opt/hmi/ID4 ]"):
                return Detection(HeadUnit.NBT_EVO_ID4, read(EVO_PLUGINS + "/NbtAad4/VERSION"))
            return Detection(HeadUnit.NBT_EVO_OTHER)
        if yes("[ -x /opt/mm/bin/NmeCmdLine ]") and yes("[ -d /var/opt/hmi/data/rw ]"):
            slot = "b" if (read(NBT_RT + "/slot") or "").lower().startswith("b") else "a"
            return Detection(HeadUnit.NBT, read(f"{NBT_RT}/slot-{slot}/version"))
    elif system == "Linux" and yes("[ -d /opt/hmi/data/ro/Plugins ]"):
        return Detection(HeadUnit.ENTRYNAV2)
    return Detection(HeadUnit.UNKNOWN)


def _local_address(host: str) -> Optional[str]:
    """The address this PC would use to reach host, None without a way there. Sends nothing."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect((host, 9))
            return probe.getsockname()[0]
        except OSError:
            return None


def _why_not(host: str, refused: bool) -> str:
    """No SSH port answered: which of the reasons is it?"""
    if refused:
        return (f"There is a device at {host}, but SSH is closed on it. Open SSH on the head unit first: "
                "the project's instructions say how.")
    local = _local_address(host)
    if local is None or (host.startswith("169.254.") and not local.startswith("169.254.")):
        return ("This PC is not connected to the car. Check that the ENET cable is plugged in at both ends and the "
                "ignition is on, then wait a minute: Windows needs that long to set up the cable.")
    return (f"The cable's network is there, but nothing answers at {host}. Check that the ignition is on and the IP "
            "address is right. A firewall on this PC can also be the reason.")


def _find_port(host: str, cancel: Cancel, timeout: float = 4.0) -> int:
    """Tries all SSH ports at the same time."""
    refused, open_ports = False, []
    with selectors.DefaultSelector() as waiting:
        try:
            for port in SSH_PORTS:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.setblocking(False)
                waiting.register(s, selectors.EVENT_WRITE, port)
                s.connect_ex((host, port))
            deadline = time.monotonic() + timeout
            while waiting.get_map() and time.monotonic() < deadline:
                cancel.check()
                for key, _ in waiting.select(0.1):
                    error = key.fileobj.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
                    waiting.unregister(key.fileobj)
                    key.fileobj.close()
                    if not error:
                        open_ports.append(key.data)
                        deadline = min(deadline, time.monotonic() + 0.5)    # a better port may be about to answer
                    elif error in (errno.ECONNREFUSED, 10061):              # 10061: the same on Windows
                        refused = True
        finally:
            for key in list(waiting.get_map().values()):
                key.fileobj.close()
    if not open_ports:
        raise DetectError(_why_not(host, refused))
    return min(open_ports, key=SSH_PORTS.index)


def _connect(paramiko, host: str, port: int, password: str, cancel: Cancel):
    # These SSH servers are from 2009: hmac-sha1 is the only check that works on an NBT Evo. Newer ones get the defaults.
    old = {"macs": [m for m in paramiko.Transport._preferred_macs if m != "hmac-sha1"]}
    for disabled in (old, None):
        cancel.check()
        client = paramiko.SSHClient()
        # a cable to one's own car: there is no known key to compare with
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            line = socket.create_connection((host, port), timeout=10)
            # Closing the client ends paramiko's wait. Shutting down the socket would not: Windows does not wake a reader
            cancel.on_cancel(line.close)
            cancel.on_cancel(client.close)
            client.connect(host, port=port, username="root", password=password, look_for_keys=False,
                           allow_agent=False, timeout=15, banner_timeout=60, auth_timeout=60,
                           disabled_algorithms=disabled, sock=line)
            return client
        except paramiko.AuthenticationException as e:
            client.close()
            cancel.check()
            raise DetectError("Connected, but the head unit did not accept the root password.") from e
        except (paramiko.SSHException, OSError, EOFError) as e:
            client.close()
            cancel.check()
            error = e
    raise DetectError(f"Something answers at {host}:{port}, but not like a head unit's SSH: {error}")


def ssh_test(host: str, password: str, log: Callable[[str], None] = print,
             cancel: Optional[Cancel] = None) -> SshStatus:
    """Read-only check that SSH is open and the root password works. Writes nothing to the head unit."""
    cancel = cancel or Cancel()
    facts = [f"Host: {host}"]
    try:
        ipaddress.IPv4Address(host)
    except ValueError as e:
        raise DetectError(f"\"{host}\" is not an IP address. The usual one is {DEFAULT_HOST}.") from e
    try:
        import paramiko
    except ImportError as e:
        raise DetectError("paramiko is missing: pip install -r requirements.txt") from e

    try:
        port = _find_port(host, cancel)
    except DetectError as e:
        # no port answered: say whether there is a device at all, without claiming SSH is the problem
        facts.append(f"No SSH port of {SSH_PORTS} answered")
        return SshStatus(reachable=False, port=None, authenticated=False, message=str(e), facts=facts)

    log(f"SSH answers at {host}:{port}")
    facts.append(f"SSH port {port} answered")
    try:
        client = _connect(paramiko, host, port, password, cancel)
    except DetectError as e:
        # the port answered, so SSH is open; the password or the banner was the problem
        wrong_password = "password" in str(e).lower()
        facts.append("Password accepted: no" if wrong_password else f"SSH handshake failed: {e}")
        return SshStatus(reachable=True, port=port, authenticated=False, message=str(e), facts=facts)
    client.close()
    facts.append("Password accepted: yes")
    return SshStatus(reachable=True, port=port, authenticated=True, ready=True,
                     message=f"SSH is open at {host}:{port} and the root password works. You are ready to install.",
                     facts=facts)


def detect_head_unit(host: str, password: str, log: Callable[[str], None] = print,
                     cancel: Optional[Cancel] = None) -> Detection:
    cancel = cancel or Cancel()
    try:
        ipaddress.IPv4Address(host)
    except ValueError as e:
        raise DetectError(f"\"{host}\" is not an IP address. The usual one is {DEFAULT_HOST}.") from e
    try:
        import paramiko
    except ImportError as e:
        raise DetectError("paramiko is missing: pip install -r requirements.txt") from e
    port = _find_port(host, cancel)
    log(f"SSH answers at {host}:{port}")
    client = _connect(paramiko, host, port, password, cancel)

    def run(command: str) -> tuple[int, str]:
        cancel.check()
        _, out, _ = client.exec_command(command, timeout=20)
        text = out.read().decode("utf-8", "replace")
        return out.channel.recv_exit_status(), text

    try:
        return identify(run)
    except (paramiko.SSHException, OSError, EOFError) as e:
        cancel.check()
        raise DetectError(f"The connection was lost: {e or type(e).__name__}") from e
    finally:
        client.close()
