"""
Mock backends for PC development and unit testing.

Two ways to use it:

  1. Via `src.hal`: just set AMBIENTSENSE_MOCK=1 and call
     `src.hal.gpio()` / `src.hal.smbus()`. No sys.modules patching.
     (This is the preferred path.)

  2. Direct import patch: call `install()` BEFORE importing `src.*`,
     so that any `import RPi.GPIO` or `import smbus2` inside third-party
     code resolves to the mocks.
"""
from __future__ import annotations

import sys
import types

from . import GPIO, smbus2


def install() -> None:
    """Patch sys.modules so `RPi.GPIO` and `smbus2` point to the mocks."""
    rpi = types.ModuleType("RPi")
    rpi.GPIO = GPIO
    sys.modules["RPi"] = rpi
    sys.modules["RPi.GPIO"] = GPIO
    sys.modules["smbus2"] = smbus2


def uninstall() -> None:
    for name in ("RPi", "RPi.GPIO", "smbus2"):
        sys.modules.pop(name, None)


def reset() -> None:
    """Clear any state left between tests."""
    GPIO.cleanup()
    smbus2.reset()