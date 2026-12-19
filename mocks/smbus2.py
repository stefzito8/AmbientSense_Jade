"""
Simulated smbus2 module for PC development and unit testing.

Drop-in replacement for smbus2.SMBus. Register values are kept in a
process-wide store, so tests and scenarios can inject values without
any hardware. Device-specific behaviour can be attached as a
"simulator" bound to an I2C address (see mocks/i2c_devices.py).
"""

from typing import Any, Dict, List, Optional, Tuple

# Process-wide register store: (address, register) -> byte
_REGISTERS: Dict[Tuple[int, int], int] = {}

# Process-wide simulators: address -> object with read/write methods
_SIMULATORS: Dict[int, Any] = {}


# ----------------------------------------------------------------------
# Low-level helpers (for tests / scenarios)
# ----------------------------------------------------------------------

def set_register(address: int, register: int, value: int) -> None:
    """Set a raw 8-bit register value."""
    _REGISTERS[(address, register)] = value & 0xFF


def get_register(address: int, register: int) -> int:
    return _REGISTERS.get((address, register), 0)


def set_register_word(address: int, register: int, value: int) -> None:
    """Set a 16-bit register (little-endian: low byte at `register`)."""
    value &= 0xFFFF
    _REGISTERS[(address, register)] = value & 0xFF
    _REGISTERS[(address, register + 1)] = (value >> 8) & 0xFF


def attach_simulator(address: int, simulator: Any) -> None:
    _SIMULATORS[address] = simulator


def detach_simulator(address: int) -> None:
    _SIMULATORS.pop(address, None)


def reset() -> None:
    """Clear all state (use in test fixtures for isolation)."""
    _REGISTERS.clear()
    _SIMULATORS.clear()


# ----------------------------------------------------------------------
# SMBus mock
# ----------------------------------------------------------------------

class SMBus:
    """Mock SMBus compatible with smbus2.SMBus."""

    def __init__(self, bus: Optional[int] = None):
        self.bus = bus
        self._closed = False

    # -- internal --

    def _check_open(self) -> None:
        if self._closed:
            raise OSError("SMBus is closed")

    def _sim(self, addr: int) -> Optional[Any]:
        return _SIMULATORS.get(addr)

    # -- single-byte --

    def read_byte(self, addr: int) -> int:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "read_byte"):
            return sim.read_byte()
        return _REGISTERS.get((addr, 0), 0)

    def write_byte(self, addr: int, value: int) -> None:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "write_byte"):
            sim.write_byte(value)
            return
        _REGISTERS[(addr, 0)] = value & 0xFF

    # -- byte at register --

    def read_byte_data(self, addr: int, cmd: int) -> int:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "read_byte_data"):
            return sim.read_byte_data(cmd)
        return _REGISTERS.get((addr, cmd), 0)

    def write_byte_data(self, addr: int, cmd: int, value: int) -> None:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "write_byte_data"):
            sim.write_byte_data(cmd, value)
            return
        _REGISTERS[(addr, cmd)] = value & 0xFF

    # -- word at register --

    def read_word_data(self, addr: int, cmd: int) -> int:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "read_word_data"):
            return sim.read_word_data(cmd)
        lo = _REGISTERS.get((addr, cmd), 0)
        hi = _REGISTERS.get((addr, cmd + 1), 0)
        return (hi << 8) | lo

    def write_word_data(self, addr: int, cmd: int, value: int) -> None:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "write_word_data"):
            sim.write_word_data(cmd, value)
            return
        value &= 0xFFFF
        _REGISTERS[(addr, cmd)] = value & 0xFF
        _REGISTERS[(addr, cmd + 1)] = (value >> 8) & 0xFF

    # -- block I/O --

    def read_i2c_block_data(self, addr: int, cmd: int, length: int) -> List[int]:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "read_i2c_block_data"):
            return list(sim.read_i2c_block_data(cmd, length))
        return [_REGISTERS.get((addr, cmd + i), 0) for i in range(length)]

    def write_i2c_block_data(self, addr: int, cmd: int, data: List[int]) -> None:
        self._check_open()
        sim = self._sim(addr)
        if sim is not None and hasattr(sim, "write_i2c_block_data"):
            sim.write_i2c_block_data(cmd, data)
            return
        for i, b in enumerate(data):
            _REGISTERS[(addr, cmd + i)] = b & 0xFF

    # -- lifecycle --

    def close(self) -> None:
        self._closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False