"""
Head unit detection placeholders.
Real implementation will probe via ENET/SSH or USB.
"""
from enum import Enum

class HeadUnit(Enum):
    CIC_HIGH = "CIC_HIGH"
    NBT = "NBT"
    NBT_EVO_ID4 = "NBT Evo ID4"
    UNKNOWN = "Unknown"

def detect_head_unit(ip: str = "169.254.199.99") -> HeadUnit:
    """Placeholder detection. Replace with real SSH/file probes."""
    # TODO: Implement real detection
    # - Try SSH and read nav version / ECU name
    # - Check for known paths
    return HeadUnit.UNKNOWN
