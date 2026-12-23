"""INMP441 MEMS microphone driver (I2S via sounddevice)."""
import math

from src.hal import audio


class Microphone:
    def __init__(self, sample_rate_hz: int = 16000, window_ms: int = 100):
        self.sample_rate_hz = int(sample_rate_hz)
        self.window_ms = int(window_ms)

    def read_rms(self) -> float:
        """Return audio RMS (0..1) over one window of int16 PCM."""
        frames = int(self.sample_rate_hz * self.window_ms / 1000)
        samples = audio.read_chunk(frames, self.sample_rate_hz)
        if not samples:
            return 0.0
        acc = sum(s * s for s in samples)
        return math.sqrt(acc / len(samples)) / 32768.0