"""Hardware Abstraction Layer.

Single point where real drivers fall back to mocks when the underlying
hardware library is not available. Kept in one file so every driver gets it.
"""

try:
    import RPi.GPIO as gpio
except ImportError:
    from mocks import GPIO as gpio

try:
    import smbus2
except ImportError:
    from mocks import smbus2

try:
    from . import audio_real as audio
except ImportError:
    from mocks import audio