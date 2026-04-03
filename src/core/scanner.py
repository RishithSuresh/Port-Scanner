"""
Core port scanning engine using multi-threaded TCP connect scans.
"""
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import List, Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal, QThread


@dataclass
class PortResult:
    port: int
    state: str          # "open" | "closed" | "filtered"
    service: str = ""
    protocol: str = "TCP"
    banner: str = ""
    response_ms: float = 0.0


@dataclass
class ScanResult:
    target: str
    start_time: float = field(default_factory=time.time)
    end_time: float = 0.0
    ports: List[PortResult] = field(default_factory=list)
    total_scanned: int = 0
    error: str = ""

    @property
    def open_ports(self) -> List[PortResult]:
        return [p for p in self.ports if p.state == "open"]

    @property
    def duration_seconds(self) -> float:
        return round(self.end_time - self.start_time, 2) if self.end_time else 0.0


class ScanWorker(QObject):
    """Qt worker that runs in a QThread to perform non-blocking scans."""
    progress = pyqtSignal(int, int)          # scanned, total
    port_found = pyqtSignal(object)          # PortResult (open only)
    finished = pyqtSignal(object)            # ScanResult
    error = pyqtSignal(str)
    status_update = pyqtSignal(str)

    def __init__(self, target: str, ports: List[int],
                 timeout: float = 1.0, max_threads: int = 200,
                 grab_banners: bool = True):
        super().__init__()
        self.target = target
        self.ports = ports
        self.timeout = timeout
        self.max_threads = max_threads
        self.grab_banners = grab_banners
        self._stop_flag = False

    def stop(self):
        self._stop_flag = True

    def run(self):
        result = ScanResult(target=self.target, start_time=time.time())
        try:
            resolved = socket.gethostbyname(self.target)
            self.status_update.emit(f"Resolved {self.target} → {resolved}")
        except socket.gaierror as e:
            result.error = f"Cannot resolve host: {e}"
            result.end_time = time.time()
            self.error.emit(result.error)
            self.finished.emit(result)
            return

        total = len(self.ports)
        result.total_scanned = total
        scanned = 0
        open_results: List[PortResult] = []

        self.status_update.emit(f"Scanning {total} ports on {resolved} …")

        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            future_map = {
                executor.submit(self._probe_port, resolved, p): p
                for p in self.ports
            }
            for future in as_completed(future_map):
                if self._stop_flag:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
                port_res: PortResult = future.result()
                scanned += 1
                self.progress.emit(scanned, total)
                if port_res.state == "open":
                    open_results.append(port_res)
                    self.port_found.emit(port_res)

        result.ports = open_results
        result.end_time = time.time()
        self.finished.emit(result)

    def _probe_port(self, ip: str, port: int) -> PortResult:
        t0 = time.perf_counter()
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(self.timeout)
                code = s.connect_ex((ip, port))
                elapsed = (time.perf_counter() - t0) * 1000
                if code == 0:
                    banner = ""
                    if self.grab_banners:
                        try:
                            s.settimeout(0.5)
                            s.send(b"HEAD / HTTP/1.0\r\n\r\n")
                            raw = s.recv(1024)
                            banner = raw.decode(errors="replace").strip()[:120]
                        except Exception:
                            pass
                    service = self._service_name(port)
                    return PortResult(port=port, state="open",
                                      service=service, banner=banner,
                                      response_ms=round(elapsed, 1))
                else:
                    return PortResult(port=port, state="closed")
        except socket.timeout:
            return PortResult(port=port, state="filtered")
        except Exception:
            return PortResult(port=port, state="closed")

    @staticmethod
    def _service_name(port: int) -> str:
        try:
            return socket.getservbyport(port, "tcp")
        except OSError:
            return ""
