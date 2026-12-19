"""
Hardware Abstraction Layer.

The rest of the codebase accesses RPi.GPIO and smbus2 *only* through
this module, so it runs unchanged on PC (with mocks) and on Raspberry.

Toggle:
    AMBIENTSENSE_MOCK=1  ->  mocks from the `mocks/` package
    (unset / 0)          ->  real RPi.GPIO and smbus2
"""
from __future__ import annotations

import os
from typing import Any


def is_mock() -> bool:
    return os.environ.get("AMBIENTSENSE_MOCK", "0") == "1"


def gpio() -> Any:
    if is_mock():
        from mocks import GPIO
        return GPIO
    import RPi.GPIO as GPIO  # type: ignore
    return GPIO


def smbus() -> Any:
    if is_mock():
        from mocks import smbus2
        return smbus2
    import smbus2  # type: ignore
    return smbus2


def open_smbus(bus: int = 1):
    return smbus().SMBus(bus)