# ⬡ NetScan Pro

> **Professional Local Port Scanner & Network Analyser**  
> A company-grade desktop application for auditing open ports and running services on your own machine.

---

## 🔒 Security Policy

NetScan Pro is **strictly limited to scanning your local system only**.

- The target selector is pre-populated with your machine's own IP addresses.
- Every scan is validated against a live list of local network interfaces before it starts.
- Any attempt to scan an external, remote, or third-party host is **automatically blocked** with an on-screen warning.
- This design ensures the tool is used ethically and in full compliance with network security laws.

---

## ✨ Features

| Feature | Details |
|---|---|
| **5 Scan Modes** | Quick Scan · Full Scan (1–65 535) · Vulnerability Scan · Custom Range · Custom Ports |
| **Multi-threaded Engine** | Up to 500 configurable threads via `concurrent.futures.ThreadPoolExecutor` |
| **Live Results** | Open ports appear in the table in real-time as they are discovered |
| **Service Detection** | Identifies the service name and description for 80+ well-known ports |
| **Banner Grabbing** | Optionally reads the first response bytes from open ports to fingerprint services |
| **Export** | Save results to **CSV**, **JSON**, or **TXT** report |
| **Persistent History** | All scan sessions are saved to `~/.netscanpro/history.json` automatically |
| **System Info Dashboard** | Displays hostname, OS, architecture, and all local IP addresses |
| **Professional Dark UI** | Deep-navy cybersecurity theme with coloured KPI cards and security indicators |
| **Local-Only Enforcement** | Security gate in both the UI and the core scan engine |

---

## 🖥️ Screenshots — UI Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│  ⬡ NetScan Pro          🔒 Security Mode Active — Local Only        │
├──────────────┬──────────────────────────────────────────────────────┤
│  🏠 Dashboard │  Dashboard                                           │
│  🔍 Scanner  │  ┌──────────┐  ┌─────────────────┐  ┌────────────┐  │
│  📋 History  │  │Sessions:0│  │Open Ports Found:│  │🔒 Secure   │  │
│  ⚙️ Settings │  └──────────┘  └─────────────────┘  └────────────┘  │
│              │                                                       │
│  🖥 HOST     │  SYSTEM INFORMATION                                   │
│  📡 IP       │  Hostname · Primary IP · OS · Architecture · Policy  │
│  v1.0.0      │                                                       │
└──────────────┴──────────────────────────────────────────────────────┘
```

---

## 📦 Download & Run (No Installation Required)

1. Download **`NetScanPro.exe`** from the `dist/` folder (or the release page).
2. Double-click it — no Python, no dependencies, no installer needed.
3. Windows SmartScreen may show a prompt on first run; click **"More info → Run anyway"**.

> The exe is self-contained and does **not** modify system files or require administrator privileges for basic scans.

---

## 🛠️ Running from Source

### Prerequisites

- Python **3.10+**
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
python main.py
```

---

## 🔨 Building Your Own Exe

```bash
python build.py
```

Output: `dist/NetScanPro.exe` — a single portable executable.

Requirements: `pip install pyinstaller` (already in `requirements.txt`).

---

## 🗂️ Project Structure

```
Port Scanner/
├── main.py                   ← Application entry point
├── build.py                  ← PyInstaller build script
├── requirements.txt
└── src/
    ├── core/
    │   ├── scanner.py        ← Multi-threaded TCP port scan engine (QThread)
    │   ├── services.py       ← 80+ well-known port descriptions & scan type definitions
    │   └── network.py        ← Local IP detection, validation & system info
    ├── ui/
    │   ├── styles.py         ← Full deep-navy dark stylesheet & colour palette
    │   ├── main_window.py    ← Main window: sidebar, security strip, status bar
    │   ├── dashboard_panel.py ← KPI cards, system info, recent sessions table
    │   ├── scanner_panel.py  ← Scan configuration, progress, live results table
    │   ├── history_panel.py  ← Searchable persistent scan history
    │   └── settings_panel.py ← User preferences (threads, timeout, export path)
    └── utils/
        └── exporter.py       ← Export scan results to CSV / JSON / TXT
```

---

## 🔍 How to Use

### 1 — Dashboard
- Displays your **hostname**, **OS**, **local IP addresses**, and **architecture**.
- Shows KPI cards: Sessions Run, Open Ports Found, Security Mode.
- Lists recent scan sessions with target, port counts, and timestamps.

### 2 — Scanner
1. **Select a target** from the dropdown (auto-populated with your local IPs).
2. **Choose a Scan Type:**
   - `Quick Scan` — 73 well-known ports
   - `Full Scan` — all 65 535 ports
   - `Vulnerability Scan` — ~30 high-risk ports
   - `Custom Range` — specify start and end port numbers
   - `Custom Ports` — comma-separated list, e.g. `22,80,443,8000-8100`
3. Adjust **Threads** (default 200) and **Timeout** (default 1s) if needed.
4. Toggle **Grab Service Banners** to fingerprint open services.
5. Click **▶ Start Scan** — results appear live in the table.
6. When complete, click **⬇ Export Results** to save as CSV, JSON, or TXT.

### 3 — History
- All past scans are automatically saved.
- Use the search bar to filter by target IP or date.
- Click **🗑 Clear History** to wipe the log.

### 4 — Settings
- Set default thread count, timeout, and export directory.
- Settings are persisted to `~/.netscanpro/settings.json`.

---

## 🚫 What Is Blocked

The following are **automatically rejected** at the security gate:

- Any public IP address (e.g. `8.8.8.8`, `1.1.1.1`)
- Any external domain (e.g. `google.com`, `example.com`)
- Any IP that does not resolve to a network interface on this machine
- Manual text entry is replaced by a locked dropdown — users cannot type arbitrary targets

---

## 📤 Export Formats

| Format | Content |
|---|---|
| **CSV** | Port, State, Service, Protocol, Response ms, Banner |
| **JSON** | Structured object with metadata + port array |
| **TXT** | Human-readable formatted report with header and summary |

---

## ⚙️ Technical Details

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| GUI Framework | PyQt6 |
| Threading | `concurrent.futures.ThreadPoolExecutor` inside a `QThread` |
| Scan Method | TCP Connect (non-privileged, no raw sockets required) |
| Service Names | `socket.getservbyport` + extended 80-port local database |
| Persistence | JSON files in `~/.netscanpro/` |
| Distribution | PyInstaller single-file exe |

---

## 📋 Requirements

```
PyQt6>=6.6.0
pyinstaller>=6.3.0
```

No third-party networking libraries are required — only Python's built-in `socket`, `concurrent.futures`, `platform`, and `json` modules are used.

---

## ⚠️ Legal & Ethical Notice

This tool is provided for **legitimate security auditing of systems you own or have explicit permission to test**.

- It is **intentionally restricted** to local-machine scanning only.
- Unauthorised port scanning of systems you do not own may violate local laws (e.g. Computer Fraud and Abuse Act, Computer Misuse Act, etc.).
- The authors accept no liability for misuse.

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

*NetScan Pro v1.0.0 · Built with Python 3 · PyQt6 · Concurrent Futures*
