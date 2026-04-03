"""
Extended service name / description database for well-known ports.
"""
from typing import List

WELL_KNOWN_PORTS = {
    20: ("FTP-Data", "File Transfer Protocol – data channel"),
    21: ("FTP", "File Transfer Protocol – control"),
    22: ("SSH", "Secure Shell"),
    23: ("Telnet", "Telnet remote login"),
    25: ("SMTP", "Simple Mail Transfer Protocol"),
    53: ("DNS", "Domain Name System"),
    67: ("DHCP", "Dynamic Host Config – server"),
    68: ("DHCP", "Dynamic Host Config – client"),
    69: ("TFTP", "Trivial File Transfer Protocol"),
    80: ("HTTP", "HyperText Transfer Protocol"),
    110: ("POP3", "Post Office Protocol v3"),
    111: ("RPC", "Remote Procedure Call"),
    119: ("NNTP", "Network News Transfer Protocol"),
    123: ("NTP", "Network Time Protocol"),
    135: ("MSRPC", "Microsoft RPC"),
    137: ("NetBIOS-NS", "NetBIOS Name Service"),
    138: ("NetBIOS-DGM", "NetBIOS Datagram Service"),
    139: ("NetBIOS-SSN", "NetBIOS Session Service"),
    143: ("IMAP", "Internet Message Access Protocol"),
    161: ("SNMP", "Simple Network Management Protocol"),
    162: ("SNMP-Trap", "SNMP Trap"),
    179: ("BGP", "Border Gateway Protocol"),
    194: ("IRC", "Internet Relay Chat"),
    389: ("LDAP", "Lightweight Directory Access Protocol"),
    443: ("HTTPS", "HTTP Secure (TLS)"),
    445: ("SMB", "Server Message Block"),
    465: ("SMTPS", "SMTP over TLS"),
    500: ("IKE", "Internet Key Exchange (IPSec)"),
    514: ("Syslog", "System Logging Protocol"),
    515: ("LPD", "Line Printer Daemon"),
    587: ("SMTP-Sub", "SMTP Submission"),
    631: ("IPP", "Internet Printing Protocol"),
    636: ("LDAPS", "LDAP over TLS"),
    993: ("IMAPS", "IMAP over TLS"),
    995: ("POP3S", "POP3 over TLS"),
    1080: ("SOCKS", "SOCKS Proxy"),
    1194: ("OpenVPN", "OpenVPN"),
    1433: ("MSSQL", "Microsoft SQL Server"),
    1434: ("MSSQL-Mon", "MSSQL Monitor"),
    1521: ("Oracle-DB", "Oracle Database"),
    1723: ("PPTP", "Point-to-Point Tunneling Protocol"),
    2049: ("NFS", "Network File System"),
    2082: ("cPanel", "cPanel Control Panel"),
    2083: ("cPanel-SSL", "cPanel SSL"),
    2181: ("ZooKeeper", "Apache ZooKeeper"),
    2375: ("Docker", "Docker API (unencrypted)"),
    2376: ("Docker-TLS", "Docker API (TLS)"),
    3000: ("Dev-HTTP", "Common dev server port"),
    3306: ("MySQL", "MySQL Database"),
    3389: ("RDP", "Remote Desktop Protocol"),
    3690: ("SVN", "Subversion"),
    4000: ("ICQ", "ICQ / custom apps"),
    4444: ("Metasploit", "Metasploit default listener"),
    5000: ("UPnP/Flask", "UPnP / Flask dev server"),
    5432: ("PostgreSQL", "PostgreSQL Database"),
    5900: ("VNC", "Virtual Network Computing"),
    5985: ("WinRM-HTTP", "Windows Remote Management HTTP"),
    5986: ("WinRM-HTTPS", "Windows Remote Management HTTPS"),
    6379: ("Redis", "Redis In-Memory Database"),
    6443: ("Kubernetes", "Kubernetes API Server"),
    6667: ("IRC", "Internet Relay Chat"),
    8000: ("HTTP-Alt", "HTTP Alternate"),
    8080: ("HTTP-Proxy", "HTTP Proxy / Alternate"),
    8443: ("HTTPS-Alt", "HTTPS Alternate"),
    8888: ("Jupyter", "Jupyter Notebook"),
    9000: ("SonarQube", "SonarQube / PHP-FPM"),
    9090: ("Prometheus", "Prometheus Metrics"),
    9200: ("Elasticsearch", "Elasticsearch REST API"),
    9300: ("ES-Cluster", "Elasticsearch Cluster"),
    10250: ("Kubelet", "Kubernetes Kubelet API"),
    27017: ("MongoDB", "MongoDB Database"),
    27018: ("MongoDB-Shard", "MongoDB Shard"),
    27019: ("MongoDB-Config", "MongoDB Config Server"),
}

QUICK_SCAN_PORTS: List[int] = sorted(WELL_KNOWN_PORTS.keys())

FULL_SCAN_PORTS: List[int] = list(range(1, 65536))

VULN_SCAN_PORTS: List[int] = [
    21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143,
    443, 445, 512, 513, 514, 1080, 1433, 1521, 2049,
    2375, 3306, 3389, 4444, 5432, 5900, 6379, 8080,
    8443, 9200, 27017,
]


def get_service_info(port: int) -> tuple:
    """Return (short_name, description) for a port number."""
    if port in WELL_KNOWN_PORTS:
        return WELL_KNOWN_PORTS[port]
    return ("Unknown", "No description available")


def get_port_list(scan_type: str, start: int = 1, end: int = 1024,
                  custom: str = "") -> List[int]:
    """Return the list of ports for the given scan type."""
    if scan_type == "Quick Scan":
        return QUICK_SCAN_PORTS
    elif scan_type == "Full Scan":
        return FULL_SCAN_PORTS
    elif scan_type == "Vulnerability Scan":
        return VULN_SCAN_PORTS
    elif scan_type == "Custom Range":
        return list(range(max(1, start), min(65535, end) + 1))
    elif scan_type == "Custom Ports":
        ports = []
        for part in custom.split(","):
            part = part.strip()
            if "-" in part:
                a, _, b = part.partition("-")
                try:
                    ports.extend(range(int(a), int(b) + 1))
                except ValueError:
                    pass
            elif part.isdigit():
                ports.append(int(part))
        return sorted(set(p for p in ports if 1 <= p <= 65535))
    return list(range(start, end + 1))
