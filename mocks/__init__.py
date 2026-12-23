"""Mock interface modules used as fallback by src.hal on PC."""
from . import GPIO, smbus2, audio


def reset() -> None:
    """Clear all state between tests."""
    GPIO.cleanup()
    smbus2.reset()
    audio.reset()