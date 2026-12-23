"""B5 — Typing on a keyboard placed on the table.

Pure detection logic: takes samples already collected, returns an Event
or None.
"""
import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Event:
    type: str
    ts: float
    confidence: float = 1.0
    sensors: List[str] = field(default_factory=list)
    features: Dict[str, Any] = field(default_factory=dict)


class B5TypingDetector:
    event_type = "b5_typing"

    def __init__(self, params: Dict[str, Any]):
        self.min_peaks = int(params["min_peaks"])
        self.accel_peak_threshold_g = float(params["accel_peak_threshold_g"])
        self.accel_rms_min = float(params["accel_rms_min"])
        self.accel_peak_max_g = float(params["accel_peak_max_g"])
        self.mic_rms_min = float(params["mic_rms_min"])
        self.mic_rms_max = float(params["mic_rms_max"])

    def evaluate(self, accel_samples, mic_samples,
                 end_ts: Optional[float] = None) -> Optional[Event]:
        """Decide whether the samples represent a typing event.

        accel_samples: list of (ax, ay, az) tuples in g.
        mic_samples:   list of RMS floats (0..1).
        """
        if not accel_samples or not mic_samples:
            return None

        deltas = [math.sqrt(x * x + y * y + z * z) - 1.0
                  for x, y, z in accel_samples]
        accel_rms = math.sqrt(sum(d * d for d in deltas) / len(deltas))
        accel_peaks = sum(1 for d in deltas
                          if abs(d) > self.accel_peak_threshold_g)
        accel_peak_max = max((abs(d) for d in deltas), default=0.0)
        mic_rms = sum(mic_samples) / len(mic_samples)

        features = {
            "accel_rms": accel_rms,
            "accel_peaks": accel_peaks,
            "accel_peak_max": accel_peak_max,
            "mic_rms": mic_rms,
        }

        if accel_peaks < self.min_peaks:
            return None
        if accel_rms < self.accel_rms_min:
            return None
        if accel_peak_max > self.accel_peak_max_g:
            return None
        if mic_rms < self.mic_rms_min:
            return None
        if mic_rms > self.mic_rms_max:
            return None

        return Event(
            type=self.event_type,
            ts=end_ts if end_ts is not None else time.monotonic(),
            confidence=1.0,
            sensors=["mpu6050", "microphone"],
            features=features,
        )