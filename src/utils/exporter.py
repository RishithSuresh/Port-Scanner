"""
Export scan results to CSV, JSON, or TXT.
"""
import csv
import json
import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.scanner import ScanResult


def _timestamp() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def export_csv(result: "ScanResult", path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["# NetScan Pro – Scan Report"])
        writer.writerow(["# Target", result.target])
        writer.writerow(["# Exported", _timestamp()])
        writer.writerow(["# Duration (s)", result.duration_seconds])
        writer.writerow([])
        writer.writerow(["Port", "State", "Service", "Protocol", "Response (ms)", "Banner"])
        for p in sorted(result.ports, key=lambda x: x.port):
            writer.writerow([p.port, p.state.upper(), p.service,
                             p.protocol, p.response_ms, p.banner])


def export_json(result: "ScanResult", path: str) -> None:
    data = {
        "meta": {
            "tool": "NetScan Pro",
            "target": result.target,
            "exported": _timestamp(),
            "duration_seconds": result.duration_seconds,
            "total_scanned": result.total_scanned,
            "open_count": len(result.open_ports),
        },
        "ports": [
            {
                "port": p.port,
                "state": p.state,
                "service": p.service,
                "protocol": p.protocol,
                "response_ms": p.response_ms,
                "banner": p.banner,
            }
            for p in sorted(result.ports, key=lambda x: x.port)
        ],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def export_txt(result: "ScanResult", path: str) -> None:
    lines = [
        "=" * 60,
        "  NetScan Pro – Scan Report",
        "=" * 60,
        f"  Target   : {result.target}",
        f"  Exported : {_timestamp()}",
        f"  Duration : {result.duration_seconds}s",
        f"  Scanned  : {result.total_scanned} ports",
        f"  Open     : {len(result.open_ports)} ports",
        "=" * 60,
        "",
        f"{'PORT':<8} {'STATE':<10} {'SERVICE':<18} {'PROTO':<6} {'MS':>6}  BANNER",
        "-" * 80,
    ]
    for p in sorted(result.ports, key=lambda x: x.port):
        banner_short = (p.banner[:30] + "…") if len(p.banner) > 30 else p.banner
        lines.append(
            f"{p.port:<8} {p.state.upper():<10} {p.service:<18} "
            f"{p.protocol:<6} {p.response_ms:>6.1f}  {banner_short}"
        )
    lines += ["", "=" * 60, "  End of Report", "=" * 60]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def export(result: "ScanResult", path: str) -> None:
    """Auto-detect format from file extension."""
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        export_csv(result, path)
    elif ext == ".json":
        export_json(result, path)
    else:
        export_txt(result, path)
