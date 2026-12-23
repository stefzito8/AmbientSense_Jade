# AmbientSense — Multisensor Indoor Event Detection

End-of-course project for **Embedded Systems** (MSc in Computer Science, A.Y. 2026/2027).
Target platform: **Raspberry Pi 3**. Architecture is **edge-first**: signal acquisition,
pre-processing, temporal correlation and event classification all run on the Pi. Only
recognized events and the system health status are sent (JSON, MQTT or HTTP/REST) to a
monitoring interface on a PC, which only displays.

---

## 1. Team

| Name                  | Student ID |
|-----------------------|------------|
| *Stefano Nicolò Zito* | *\<to be filled\>* |
| *Dawoood Ahmed*       | *\<to be filled\>* |
| *Vilde Erdal Kørner*  | *\<to be filled\>* |

Raspberry Pi ID (for the BOM checking tool): *\<to be filled\>*

---

## 2. Chosen events

| ID | Event                                    | Sensors                    | Live / Video        |
|----|------------------------------------------|----------------------------|---------------------|
| B5 | Typing on a keyboard placed on the table | Microphone + Accelerometer | *\<live or video\>* |
| B1 | Single knock on the table                | Microphone + Accelerometer | *\<live or video\>* |
| C4 | Light switched on with a person present  | PIR + Light sensor         | *\<live or video\>* |

> Update this table once the group confirms the 3 events. If any event is not
> from the catalog (Section 5 of the brief), it must be approved by email by both
> lecturers **before** development starts.

---

## 3. Reference architecture — module map

| Brief module | Folder | Requirement | Task |
|---|---|---|---|
| 7.1 Input | `src/input/` | R1, R2 (sync) | Read sensors, attach a shared timestamp to each sample |
| 7.2 Detection & Fusion | `src/detection/` | R2 (features, windows), R3 | Clean, extract features, sliding windows, classify events |
| 7.3 Logging | `src/event_logging/` | R4 | Store recognized events locally (JSON Lines / SQLite) |
| 7.4 Communication | `src/communication/` | R5 | Send events + health status to PC (MQTT / HTTP) |
| 7.5 Local Notification | `src/notification/` | R6 | Show event labels on the OLED display |
| 7.6 User Interface (PC) | `ui/` | R5 (receiver) | Dashboard on the PC — **display only, no processing** |
| 7.7 Configuration | `src/config/` + `config/` | R7 | Single source of truth for all runtime parameters |
| HAL + mocks (dev only) | `src/hal/`, `mocks/` | — | Hardware abstraction and PC-side mock backends |

---

## 4. Repository structure


```
AmbientSense_Jade/
├── .gitignore # rules that keep the repo clean
├── pyproject.toml # deps + tooling (pytest, ruff, black, mypy)
├── conftest.py # pytest bootstrap: installs mocks before src imports
├── README.md # this file
│
├── config/
│ ├── config.example.yaml # template — always valid, copied from config.yaml
│ └── config.yaml # active configuration used in the demo (R7)
│
├── mocks/ # PC-only backends (never installed on the Pi)
│ ├── init.py # install()/uninstall()/reset() for sys.modules patching
│ ├── GPIO.py # drop-in for RPi.GPIO
│ └── smbus2.py # minimal register-store SMBus mock
│
├── src/
│ ├── init.py
│ ├── main.py # entry point: composes modules 7.1 → 7.5
│ │
│ ├── hal/
│ │ └── init.py # gpio(), smbus(), open_smbus(), is_mock()
│ │
│ ├── config/
│ │ ├── init.py # re-export load_config
│ │ └── loader.py # YAML → typed dataclasses (R7)
│ │
│ ├── input/ # 7.1 — sensor drivers (real hardware)
│ ├── detection/ # 7.2 — features, windows, fusion, event detectors
│ ├── event_logging/ # 7.3 — JSON Lines / SQLite logger
│ ├── communication/ # 7.4 — MQTT / HTTP sender + health
│ └── notification/ # 7.5 — OLED display abstraction
│
├── tests/
│ ├── conftest.py # per-suite fixtures
│ ├── fakes/ # Fake<Sensor> classes for detector tests
│ └── test_*.py
│
├── ui/ # 7.6 — PC dashboard (Flask / Streamlit)
├── docs/
│ ├── layout.md # room diagram + sensor orientation
│ └── architecture.md # notes on module interactions
└── logs/ # runtime output (git-ignored)
```
---

## 5. What each file does

### Root
- **`.gitignore`** — keeps `.venv/`, `.idea/`, `__pycache__/`, `logs/` and other local artifacts out of Git. The rule `.idea/` is essential: never commit PyCharm's local config.
- **`pyproject.toml`** — single source of truth for dependencies and tooling. Optional extras: `[dev]` (pytest/ruff/black/mypy), `[rpi]` (hardware drivers, install only on the Pi), `[ui]` (Flask for the PC dashboard).
- **`conftest.py`** — runs before pytest imports anything from `src`. It sets `AMBIENTSENSE_MOCK=1` and patches `sys.modules` so that `import RPi.GPIO` and `import smbus2` resolve to the mocks. **Do not delete.**
- **`README.md`** — this file.

### `config/`
- **`config.yaml`** — the actual configuration used at runtime. Every threshold, pin, address, label, network endpoint lives here. Changing a value must not require touching code (R7).
- **`config.example.yaml`** — identical template kept alongside; useful as documentation and as a safe file to reference in the README. Copy it whenever you need a fresh config.

### `mocks/` (PC only — never installed on the Pi)
- **`__init__.py`** — `install()` patches `sys.modules` so `RPi.GPIO` and `smbus2` point to the mocks; `uninstall()` reverts; `reset()` clears state between tests.
- **`GPIO.py`** — drop-in replacement for `RPi.GPIO` (constants, `setup`, `input`, `output`, `PWM`, `cleanup`).
- **`smbus2.py`** — minimal `SMBus` mock backed by a `(addr, register) → byte` dict. **No device simulators** on purpose: mocking the transport is enough to run drivers on PC; mocking device behaviour would be fragile and would diverge from the real chip.

### `src/`
- **`main.py`** — entry point. Reads the config, builds the sensors, wires logger/communication/notification, starts the loop. Contains no logic of its own.
- **`hal/__init__.py`** — hardware abstraction. Every driver goes through `hal.gpio()` / `hal.smbus()` / `hal.open_smbus()`. This is the **only** place where "mock vs. real" is decided, controlled by the `AMBIENTSENSE_MOCK` environment variable.
- **`config/loader.py`** — YAML parser that produces typed dataclasses (`Config`, `SystemCfg`, `SensorEntry`, `EventEntry`, `LoggingCfg`, `CommunicationCfg`, `NotificationCfg`). Raises `ConfigError` with a clear message on missing keys. **Never** open YAML directly from other modules.
- **`input/`** — one module per sensor (`pir.py`, `ultrasonic.py`, `dht22.py`, `mpu6050.py`, `veml7700.py`, `microphone.py`). Each exposes `read() -> Sample` with a shared `time.monotonic()` timestamp (R2 — synchronization).
- **`detection/`** — sliding windows, feature extraction, fusion, and one file per event under `events/`. Adding a new event means adding one file here and one entry in `config.yaml`.
- **`event_logging/`** — appends recognized events (timestamp, type, confidence, sensors, features) to `logs/events.jsonl` (R4).
- **`communication/`** — sends JSON over MQTT or HTTP with retry on failure; caches unsent events in the local log until the network is back (R5).
- **`notification/`** — `Display` ABC + `OLEDDisplay` (real SSD1306) + `MockDisplay` (records strings, used in tests). Labels are read from `config.yaml` (R6).

### `tests/`
- **`conftest.py`** — per-suite fixtures (mock reset, config fixture, fake sensors).
- **`fakes/`** — `Fake<Sensor>` classes exposing the same `read() -> Sample` interface as real drivers. **Detector tests must use these, not `smbus2`.** Only one small integration test per driver touches the `smbus2` mock to verify register parsing.
- **`test_*.py`** — unit and integration tests.

### `ui/`
- Dashboard on the PC (module 7.6). **Display only** — the brief forbids any signal processing on the PC. Runs as a separate program, no `__init__.py`, no import from `src/`.

### `docs/`
- **`layout.md`** — room diagram, station position, sensor orientation, empty-room ultrasonic reference distance. Required by the brief: the events that can be recognized depend on it.
- **`architecture.md`** — free-form notes on module interactions and design decisions.

---

## 6. Requirements

- Python **3.9+**
- pip (venv recommended)
- On the Raspberry Pi 3: `RPi.GPIO`, `smbus2`, `luma.oled`, `adafruit-circuitpython-dht`, `adafruit-circuitpython-veml7700` (installed via the `[rpi]` extra)

---

## 7. Setup — PC (development, no hardware)

The goal is that **anyone can clone the repo and run everything on a PC without the Raspberry**.

### 7.1 Clone and create a virtual environment

```powershell
# Windows PowerShell
git clone <repo-url> AmbientSense_Jade
cd AmbientSense_Jade
python -m venv .venv
.\.venv\Scripts\Activate.ps1