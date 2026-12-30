"""
Head unit detection over ENET/SSH. Only reads: nothing here changes a file on the head unit.
The paths are the ones the upstream installers check before they install.
"""
import socket
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional

DEFAULT_HOST = "169.254.199.99"
SSH_PORTS = (22, 31, 8000)      # 31 and 8000: NBTs opened with other tools (nbt-aacp)
EVO = "/net/hu-omap"            # an NBT Evo's second processor, seen from the first
EVO_PLUGINS = EVO + "/fs/sda1/opt/hmi/data/ID4/Plugins"
NBT_RT = "/var/opt/hmi/data/rw/NbtAndroidAutoRT"


class HeadUnit(Enum):
    NBT = "NBT"
    NBT_EVO_ID4 = "NBT Evo ID4"
    NBT_EVO_OTHER = "NBT Evo without iDrive 4"
    ENTRYNAV2 = "EntryNav2"
    UNKNOWN = "Unknown"


@dataclass
class Detection:
    unit: HeadUnit
    installed: Optional[str] = None     # version of the CarPlay / Android Auto software on it


class DetectError(Exception):
    pass


def identify(run: Callable[[str], tuple[int, str]]) -> Detection:
    """Tell the head unit from read-only commands. run(command) returns (exit status, output)."""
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


def _find_port(host: str) -> int:
    for port in SSH_PORTS:
        try:
            socket.create_connection((host, port), timeout=4).close()
            return port
        except OSError:
            continue
    raise DetectError(f"Nothing answers at {host}. Check the ENET cable, the ignition and the IP address, "
                      "and that SSH is open on the head unit.")


def _connect(paramiko, host: str, port: int, password: str):
    # These SSH servers are from 2009: hmac-sha1 is the only check that works on an NBT Evo. Newer ones get the defaults.
    old = {"macs": [m for m in paramiko.Transport._preferred_macs if m != "hmac-sha1"]}
    for disabled in (old, None):
        client = paramiko.SSHClient()
        # a cable to one's own car: there is no known key to compare with
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(host, port=port, username="root", password=password, look_for_keys=False,
                           allow_agent=False, timeout=15, banner_timeout=60, auth_timeout=60,
                           disabled_algorithms=disabled)
            return client
        except paramiko.AuthenticationException as e:
            client.close()
            raise DetectError("The head unit did not accept the root password.") from e
        except (paramiko.SSHException, OSError, EOFError) as e:
            client.close()
            error = e
    raise DetectError(f"SSH connection to {host} failed: {error}")


def detect_head_unit(host: str, password: str, log: Callable[[str], None] = print) -> Detection:
    try:
        import paramiko
    except ImportError as e:
        raise DetectError("paramiko is missing: pip install -r requirements.txt") from e
    port = _find_port(host)
    log(f"SSH answers at {host}:{port}")
    client = _connect(paramiko, host, port, password)

    def run(command: str) -> tuple[int, str]:
        _, out, _ = client.exec_command(command, timeout=20)
        text = out.read().decode("utf-8", "replace")
        return out.channel.recv_exit_status(), text

    try:
        return identify(run)
    except (paramiko.SSHException, OSError, EOFError) as e:
        raise DetectError(f"The connection was lost: {e or type(e).__name__}") from e
    finally:
        client.close()
