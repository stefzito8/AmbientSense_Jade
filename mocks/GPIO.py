"""
Simulated RPi.GPIO module (mock.GPIO) for PC development and automated unit testing.
"""

BOARD = 10
BCM = 11

OUT = 0
IN = 1

LOW = 0
HIGH = 1

PUD_OFF = 20
PUD_DOWN = 21
PUD_UP = 22

_mode = None
_warnings = True
_pin_modes = {}
_pin_states = {}


def setmode(mode):
    global _mode
    _mode = mode


def getmode():
    return _mode


def setwarnings(flag: bool):
    global _warnings
    _warnings = bool(flag)


def setup(channel, direction, pull_up_down=PUD_OFF, initial=None):
    _pin_modes[channel] = direction
    if initial is not None and direction == OUT:
        _pin_states[channel] = initial
    elif channel not in _pin_states:
        _pin_states[channel] = HIGH if pull_up_down == PUD_UP else LOW


def input(channel):
    return _pin_states.get(channel, LOW)


def output(channel, state):
    _pin_states[channel] = HIGH if state else LOW


def cleanup(channel=None):
    global _mode
    _mode = None
    _pin_modes.clear()
    _pin_states.clear()


class PWM:
    def __init__(self, channel: int, frequency: float):
        self.channel = channel
        self.frequency = frequency
        self.duty_cycle = 0.0
        self.running = False

    def start(self, duty_cycle: float):
        self.duty_cycle = float(duty_cycle)
        self.running = True

    def ChangeDutyCycle(self, duty_cycle: float):
        self.duty_cycle = float(duty_cycle)

    def stop(self):
        self.running = False

