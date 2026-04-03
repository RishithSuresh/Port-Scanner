"""
Local network interface detection and target validation.

Only targets that resolve to an IP address owned by THIS machine
are permitted. All external hosts are blocked at the validation layer.
"""
import socket
import platform
from typing import Set, List, Dict


# ──────────────────────────────────────────────────────────────────────────────
# IP Discovery
# ──────────────────────────────────────────────────────────────────────────────

def get_local_ips() -> Set[str]:
    """Return every IP address (and alias) that belongs to this machine."""
    ips: Set[str] = {"127.0.0.1", "localhost", "::1"}

    hostname = socket.gethostname()
    ips.add(hostname.lower())

    # All IPs bound to this hostname
    try:
        for info in socket.getaddrinfo(hostname, None):
            if info[0] == socket.AF_INET:        # IPv4 only
                ips.add(info[4][0])
    except Exception:
        pass

    # Outbound LAN IP (connects to 8.8.8.8 but does NOT send any traffic)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1)
        s.connect(("8.8.8.8", 80))
        ips.add(s.getsockname()[0])
        s.close()
    except Exception:
        pass

    return ips


def get_local_ip_list() -> List[str]:
    """
    Return a sorted, de-duplicated list of local IPs for display in the UI.
    127.0.0.1 is always first; non-routable entries are filtered out.
    """
    raw = get_local_ips()
    display: List[str] = []

    for ip in sorted(raw):
        if ip in ("localhost", "::1"):
            continue
        if ip not in display:
            display.append(ip)

    # Ensure loopback is at the top
    if "127.0.0.1" in display:
        display.remove("127.0.0.1")
    display.insert(0, "127.0.0.1")

    return display


# ──────────────────────────────────────────────────────────────────────────────
# Validation
# ──────────────────────────────────────────────────────────────────────────────

def is_local_target(target: str) -> bool:
    """
    Return True only when *target* resolves to an IP that belongs to this
    machine. Rejects all external / remote hosts.
    """
    if not target:
        return False

    local = get_local_ips()

    # Direct string match (catches "localhost", hostname, etc.)
    if target.strip().lower() in local:
        return True

    # DNS resolution check
    try:
        resolved = socket.gethostbyname(target.strip())
        return resolved in local
    except Exception:
        return False


def resolve_target(target: str) -> str:
    """Resolve hostname → IP. Returns original string on failure."""
    try:
        return socket.gethostbyname(target.strip())
    except Exception:
        return target.strip()


# ──────────────────────────────────────────────────────────────────────────────
# System Info
# ──────────────────────────────────────────────────────────────────────────────

def get_system_info() -> Dict[str, str]:
    """Return a snapshot of host system information for the dashboard."""
    hostname = socket.gethostname()
    try:
        primary_ip = socket.gethostbyname(hostname)
    except Exception:
        primary_ip = "Unknown"

    all_ips = [ip for ip in get_local_ip_list()]

    return {
        "hostname":   hostname,
        "primary_ip": primary_ip,
        "all_ips":    ", ".join(all_ips),
        "os":         f"{platform.system()} {platform.release()}",
        "machine":    platform.machine(),
        "python":     platform.python_version(),
    }
