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

Raspberry Pi ID : *12*

---

## 2. Chosen events

| ID | Event | Sensors | Status |
|----|-------|---------|--------|
| B5 | Typing on a keyboard placed on the table | Microphone + Accelerometer | Implemented (PC mock mode) |
| *\<TBD\>* | *\<to be chosen\>* | *\<to be chosen\>* | *\<not started\>* |
| *\<TBD\>* | *\<to be chosen\>* | *\<to be chosen\>* | *\<not started\>* |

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
├── .gitignore
├── pyproject.toml
├── conftest.py # project conftest.py (pytest fixture for mocks)
├── README.md # this file
│
├── config/
│ ├── config.example.yaml # template for config.yaml
│ └── config.yaml # actual config used at runtime
│
├── mocks/
│ ├── init.py
│ ├── GPIO.py # drop-in replacement for RPi.GPIO
│ ├── smbus2.py # drop-in replacement for smbus2
│ ├── audio.py # drop-in replacement for sounddevice
│
├── src/
│ ├── main.py # orchestrates the systems
│ ├── hal/
│ │ ├── init.py # platform check: real vs mock
│ │ ├── audio_real.py # I2S backend (sounddevice)
│ │ └── ...
│ ├── config/
│ │ ├── init.py
│ │ └── loader.py # automatic parser config.yaml → Config dataclass
│ ├── input/
│ │ ├── mpu6050.py # MPU6050 driver
│ │ ├── microphone.py # I2S microphone driver
│ │ └── b5_sensors.py # manages B5 Sensor Group
│ ├── detection/
│ │ ├── b5_typing.py # B5 event detector: takes data from b5_sensors.py, extracts features, classifies events
│ ├── event_logging/
│ ├── communication/
│ └── notification/
│
├── tests/
│ ├── conftest.py
│ ├── test_mpu6050.py
│ ├── test_b5_sensors.py
│ └── test_b5_typing.py
│
├── ui/ # not started
├── docs/
│ └── layout.md # room diagram (to be filled)
```
---


---

## 5. What each file does

### Root
- **`.gitignore`** — keeps `.venv/`, `.idea/`, `__pycache__/`, `logs/` out of Git.
- **`pyproject.toml`** — dependencies + tooling. Extras: `[dev]`, `[rpi]`, `[ui]`.
- **`conftest.py`** — pytest bootstrap; resets mock state between tests. The HAL does the
  real-vs-mock selection at import time (see `src/hal/__init__.py`).
- **`README.md`** — this file.

### `config/`
- **`config.yaml`** — active configuration. All thresholds, pins, addresses, labels,
  network endpoints. Changing a value must not require touching code (R7).
- **`config.example.yaml`** — template.

### `mocks/` (PC only)
- **`GPIO.py`** — drop-in for `RPi.GPIO`.
- **`smbus2.py`** — minimal `SMBus` mock (register store only; no device simulators).
- **`audio.py`** — mock audio interface (`set_rms`, `read_chunk`).

### `src/`
- **`main.py`** — entry point. Orchestrates the B5 vertical slice; no domain logic except
  exception handling. In mock mode it can load a scenario via `AMBIENTSENSE_SCENARIO`.
- **`hal/__init__.py`** — **the only place** where real vs mock is decided: platform
  check (Raspberry Pi → real; PC → mock). Domain never sees this.
- **`config/loader.py`** — YAML → typed dataclasses. Raises `ConfigError` with a clear
  message on missing keys.
- **`input/mpu6050.py`** — driver: reads 14 bytes via `smbus2`, converts to `(ax, ay, az)`
  in g and `(gx, gy, gz)` in deg/s.
- **`input/microphone.py`** — driver: reads PCM via `hal.audio()`, returns RMS (0..1).
- **`input/b5_sensors.py`** — `B5SensorGroup` (analogous to `ParkingGarage`): manages the
  two sensors used by B5; exposes `collect_window(duration_s) → (accel, mic)` and
  `cleanup()`. Knows nothing about mocks.
- **`detection/b5_typing.py`** — `B5TypingDetector`: pure rule on `(accel, mic)` samples;
  returns `Event | None`. No hardware, no mocks.

### `tests/`
- **`test_mpu6050.py`** — driver test with `@patch.object(smbus2, "SMBus")`.
- **`test_b5_sensors.py`** — group test with `@patch.object(MPU6050, "read_acceleration")`
  and `@patch.object(Microphone, "read_rms")`.
- **`test_b5_typing.py`** — detector test with pure data (tuples of g, floats of RMS).

---

## 6. Requirements

- Python **3.9+**
- pip (venv recommended)
- On PC: nothing else — mocks are bundled.
- On Raspberry Pi 3: `[rpi]` extra + system packages (see Section 8).

---

## 7. Setup — PC (development, no hardware)

### 7.1 Clone and create a virtual environment

```
in powershell:
# Windows PowerShell
git clone <repo-url> AmbientSense_Jade
cd AmbientSense_Jade
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 7.2 Install
```
bash:
pip install -e ".[dev]"
```
Do not install [rpi] on PC. If pip list shows RPi.GPIO, smbus2,
sounddevice, luma.oled or adafruit-* in your PC venv, uninstall them:
```
in powershell:
pip uninstall sounddevice smbus2 RPi.GPIO -y
```
## 8. GIT workflow 
i guess you already know how to use git, but here are some good rules to follow, just in case:
- Never commit .idea/, .venv/, __pycache__/, logs/. They are in .gitignore.
- from noe on: One feature = one branch. Do not work on Main directlu.
- in src/input/ you only make a sensor file if needed and make one file per event, in src/detection/ only one file per event.
- test before every push.
- Import rule: code in src/ accesses hardware only through src.hal. No direct
    import RPi.GPIO or import smbus2 anywhere else in src/.