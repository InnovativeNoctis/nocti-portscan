# Nocti-PortScan

**Nocti-PortScan** is a modular and professional port scanning tool written in Python 3.11+, designed to provide a scalable, async-ready framework for network scanning. It serves as the foundation for a broader cybersecurity toolkit and emphasizes clean architecture, maintainability, and performance.

---

## Table of Contents

* [Project Structure](#project-structure)
* [Folder Breakdown](#folder-breakdown)
* [Core Libraries](#core-libraries)
* [Design Principles](#design-principles)
* [Class Diagram & Relationships](#class-diagram--relationships)
* [Testing](#testing)
* [Future-Proof Features](#future-proof-features)

---

## Project Structure

```text
nocti-portscan/
├── nocti_portscan/
│   ├── core/
│   │   ├── engine.py       # Contains ScanEngine class to orchestrate scans and manage concurrency
│   │   ├── config.py       # Contains Config class to load and manage configuration
│   │   └── __init__.py
│   │
│   ├── scanners/
│   │   ├── tcp_connect.py  # Contains TCPConnectScanner class to perform TCP connect scans
│   │   ├── banner.py       # Contains BannerGrabber class for service/banner detection
│   │   └── __init__.py
│   │
│   ├── models/
│   │   ├── result.py       # Contains ScanResult class and PortStatus Enum
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── network.py      # IP validation, hostname resolution, and helper functions (functional, not class-based)
│   │   ├── logger.py       # Optional Logger class or module-level logging functions
│   │   └── __init__.py
│   │
│   └── __init__.py
│
├── cli.py                  # Command-line interface (functional, not class-based)
├── config.yaml             # Structured configuration for scan parameters, logging, and output
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── tests/                  # Unit and integration tests
```

---

## Folder Breakdown

### Core (`nocti_portscan/core/`)

* **engine.py** – Contains the `ScanEngine` class. Coordinates multiple scanners, manages concurrency and async tasks, aggregates scan results, and schedules scans.
* **config.py** – Contains the `Config` class. Loads configuration from `config.yaml` and provides settings such as timeouts, threads, scan profiles, and rate limits.

**Libraries:** `asyncio`, `typing`, `pyyaml`, `dataclasses`, optional `aiolimiter`

---

### Scanners (`nocti_portscan/scanners/`)

* **tcp_connect.py** – Contains the `TCPConnectScanner` class. Performs TCP connect scans, iterates over port ranges, handles timeouts, and returns structured results.
* **banner.py** – Contains the `BannerGrabber` class. Connects to open ports to retrieve banners and detect services/protocols.

**Libraries:** `socket`, `asyncio`, `typing`, `re`

---

### Models (`nocti_portscan/models/`)

* **result.py** – Contains the `ScanResult` class for structured storage of scan results, and the `PortStatus` Enum representing port states (`OPEN`, `CLOSED`, `FILTERED`). Provides standardized methods to format and handle scan results.

**Libraries:** `dataclasses`, `enum`, `typing`

---

### Utilities (`nocti_portscan/utils/`)

* **network.py** – Functional helpers for IP validation, hostname resolution, and networking utilities.
* **logger.py** – Optional `Logger` class or module-level logging functions for centralized logging with optional colored output.

**Libraries:** `ipaddress`, `socket`, `logging`, optional `rich`

---

### CLI (`cli.py`)

* Functional CLI entry point using `Typer`. Parses arguments and triggers scans via `ScanEngine`. Lightweight and user-friendly.

**Libraries:** `typer`, `rich`

---

## Core Libraries

### Standard Libraries

* `asyncio` – Concurrency and async operations
* `socket` – Networking and connection handling
* `ipaddress` – IP validation and manipulation
* `dataclasses` – Structured data storage for classes
* `enum` – PortStatus Enum and other status types
* `logging` – Centralized logging
* `typing` – Type hints and code clarity
* `time` – Performance measurements

### External Libraries

* `typer` – Command-line interface
* `rich` – Colored and formatted output
* `pyyaml` – Structured configuration parsing

### Optional / Future Libraries

* `aiolimiter` – Rate limiting for async tasks
* `aiofiles` – Async file handling
* `aiodns` – Async DNS resolution
* `httpx` – Async HTTP requests (for future modules)

---

## Design Principles

* **Lightweight OOP:** Core scanning logic encapsulated in dedicated classes (`ScanEngine`, `TCPConnectScanner`, `BannerGrabber`, `ScanResult`).
* **Enums for clarity:** `PortStatus` Enum standardizes port states across the project.
* **Async-ready:** Engine and scanner modules designed to integrate with asyncio for high-performance scanning.
* **Modular:** Separation of CLI, scanning logic, utilities, and data models ensures maintainability and scalability.
* **Type-safe:** Full usage of type hints and structured dataclasses for code clarity.
* **Extensible:** Designed to easily integrate future scanning modules (UDP, SYN, web recon) or C-optimized extensions.

---

## Class Diagram & Relationships

```text
                +-----------------+
                |    ScanEngine   |   <-- orchestrates scans, manages concurrency
                +-----------------+
                | - config: Config|
                |-----------------|
                | + run_scan()    |
                | + gather_results() |
                +-----------------+
                  /        \
                 /          \
                v            v
   +-------------------+  +-----------------+
   | TCPConnectScanner |  | BannerGrabber   |  <-- optional/future
   +-------------------+  +-----------------+
   | - target: str     |  | - target: str   |
   | - ports: list[int]|  | - ports: list   |
   |-------------------|  |-----------------|
   | + scan_port()     |  | + grab_banner() |
   | + scan_range()    |  +-----------------+
   +-------------------+
            |
            v
   +-------------------+
   |   ScanResult      |  <-- stores results of each port scan
   +-------------------+
   | - port: int       |
   | - status: PortStatus |
   | - banner: str     |
   +-------------------+

PortStatus Enum:
- OPEN
- CLOSED
- FILTERED
```

**How it works:**

1. `ScanEngine` creates instances of scanners (`TCPConnectScanner`, `BannerGrabber`) for a target.
2. Each scanner scans the target ports and returns `ScanResult` objects.
3. `ScanResult` objects include the `PortStatus` Enum for standardized states.
4. `ScanEngine` aggregates all results and passes them to the CLI or logging system.

---

## Testing

* `tests/` folder contains unit and integration tests for scanners, engine, models, and utilities.
* Recommended testing tools: `pytest` and `pytest-asyncio` for async test cases.

---

## Future-Proof Features

* Async high-speed scanning across large port ranges
* Multiple scan types (TCP, UDP, SYN, etc.)
* Banner grabbing and service detection
* Plugin system for adding new scan modules
* Distributed scanning across multiple targets
* Optional C acceleration modules for performance
* Full integration into a larger cybersecurity toolkit