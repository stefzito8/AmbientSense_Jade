"""Mock audio interface for PC development."""
import math

_RMS = 0.0


def set_rms(rms: float) -> None:
    global _RMS
    _RMS = max(0.0, min(1.0, float(rms)))


def read_chunk(frames: int, sample_rate: int):
    peak = int(_RMS * math.sqrt(2.0) * 32767)
    if peak == 0:
        return [0] * frames
    w = 2.0 * math.pi * 440.0 / sample_rate
    return [int(peak * math.sin(w * i)) for i in range(frames)]


def reset() -> None:
    global _RMS
    _RMS = 0.0