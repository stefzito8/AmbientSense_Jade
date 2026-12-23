"""B5 sensor group — manages the two sensors used by event B5.

Equivalent of ParkingGarage for event B5 (typing on a keyboard):
- MPU-6050 on the table (accelerometer)
- INMP441 microphone

The class knows nothing about mocks. On PC, src.hal transparently feeds
the mocks instead of the real drivers.
"""
from .mpu6050 import MPU6050
from .microphone import Microphone


class B5SensorGroup:
    def __init__(self, config):
        mpu_cfg = config.sensors["mpu6050"].params
        mic_cfg = config.sensors["microphone"].params

        self.accel_rate_hz = float(mpu_cfg["sample_rate_hz"])
        self.mic_rate_hz = 1000.0 / float(mic_cfg["window_ms"])

        self.mpu6050 = MPU6050(bus_number=mpu_cfg["bus"])
        self.microphone = Microphone(
            sample_rate_hz=mic_cfg["sample_rate_hz"],
            window_ms=mic_cfg["window_ms"],
        )

    def read_acceleration(self):
        """Single acceleration sample: (ax, ay, az) in g."""
        return self.mpu6050.read_acceleration()

    def read_audio_rms(self) -> float:
        """Single audio RMS sample."""
        return self.microphone.read_rms()

    def collect_window(self, duration_s: float):
        """Collect one window of acceleration + audio samples.

        Returns (accel_list, mic_list).
        """
        n_accel = max(1, int(duration_s * self.accel_rate_hz))
        n_mic = max(1, int(duration_s * self.mic_rate_hz))
        accel = [self.read_acceleration() for _ in range(n_accel)]
        mic = [self.read_audio_rms() for _ in range(n_mic)]
        return accel, mic

    def cleanup(self) -> None:
        self.mpu6050.close()