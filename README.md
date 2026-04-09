# Sysmon 🖥️

A lightweight, real-time **System Monitor** that tracks CPU usage, memory consumption, disk I/O, network activity, and running processes — all from a single dashboard.

---

## 📋 Table of Contents

- [About](#about)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Screenshots](#screenshots)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## About

**Sysmon** is a system monitoring tool designed to give you real-time insights into the health and performance of your machine. Whether you are a developer debugging resource-heavy applications or a system administrator keeping an eye on a server, Sysmon provides the metrics you need in a clean and easy-to-read format.

---

## Features

- 📊 **CPU Monitoring** — Real-time CPU utilization per core and overall load average
- 🧠 **Memory Usage** — Live tracking of RAM and swap space consumption
- 💾 **Disk I/O** — Read/write speeds and storage utilization for all mounted drives
- 🌐 **Network Statistics** — Inbound/outbound bandwidth and packet counts per interface
- ⚙️ **Process Manager** — List all running processes with PID, CPU %, memory %, and status
- 🔔 **Threshold Alerts** — Configurable alerts when resource usage exceeds defined limits
- 🗂️ **Logging** — Persist metrics to log files for historical analysis
- 🖥️ **Cross-Platform** — Works on Linux, macOS, and Windows

---

## Tech Stack

| Component      | Technology            |
|----------------|-----------------------|
| Language       | Python / C / Shell    |
| UI             | Terminal (curses) / Web dashboard |
| Data storage   | JSON / SQLite         |
| Visualization  | Charts / Graphs       |

> *(This section will be updated as the project progresses.)*

---

## Getting Started

### Prerequisites

- Python 3.8 or higher (or the relevant runtime for the project language)
- `pip` package manager
- Git

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/KulkarniSukrut/Sysmon.git
   cd Sysmon
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run Sysmon**

   ```bash
   python sysmon.py
   ```

---

## Usage

```
usage: sysmon.py [-h] [--interval INTERVAL] [--log] [--alert CPU MEM DISK]

optional arguments:
  -h, --help              Show this help message and exit
  --interval INTERVAL     Refresh interval in seconds (default: 1)
  --log                   Enable logging of metrics to a file
  --alert CPU MEM DISK    Set alert thresholds (e.g. --alert 90 80 85)
```

**Example — run with a 2-second refresh and logging enabled:**

```bash
python sysmon.py --interval 2 --log
```

---

## Project Structure

```
Sysmon/
├── sysmon.py          # Main entry point
├── monitor/
│   ├── cpu.py         # CPU metrics collector
│   ├── memory.py      # Memory metrics collector
│   ├── disk.py        # Disk I/O metrics collector
│   ├── network.py     # Network metrics collector
│   └── process.py     # Process manager
├── ui/
│   ├── dashboard.py   # Terminal/web dashboard renderer
│   └── alerts.py      # Alert manager
├── logs/              # Generated log files (git-ignored)
├── requirements.txt   # Python dependencies
└── README.md
```

> *(This structure will be updated as files are added to the repository.)*

---

## Screenshots

> Screenshots and demo GIFs will be added once the UI is complete.

---

## Roadmap

- [x] Repository initialised
- [ ] Core CPU & memory monitoring
- [ ] Disk and network monitoring
- [ ] Process manager
- [ ] Terminal dashboard (curses)
- [ ] Configurable alert system
- [ ] Logging and historical data
- [ ] Web-based dashboard
- [ ] Packaging and distribution

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

Please make sure your code follows the existing style and that all tests pass before submitting.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

> **Note:** This project is currently under active development. Features and documentation will be updated regularly.

