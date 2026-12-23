from unittest import TestCase
from unittest.mock import patch, MagicMock

from src.input.b5_sensors import B5SensorGroup
from src.input.microphone import Microphone
from src.input.mpu6050 import MPU6050
from src.config.loader import (
    Config, SystemCfg, SensorEntry, EventEntry,
    LoggingCfg, CommunicationCfg, NotificationCfg,
)


def _config():
    return Config(
        system=SystemCfg(name="test", rpi_id="test"),
        sensors={
            "mpu6050": SensorEntry(enabled=True, params={
                "bus": 1, "address": 0x68, "sample_rate_hz": 100,
            }),
            "microphone": SensorEntry(enabled=True, params={
                "sample_rate_hz": 16000, "window_ms": 100,
            }),
        },
        events={},
        logging=LoggingCfg(file="logs/test.jsonl", format="jsonl"),
        communication=CommunicationCfg(protocol="mqtt"),
        notification=NotificationCfg(display_duration_s=3.0, labels={}),
        path="test",
        raw={},
    )


class TestB5SensorGroup(TestCase):

    @patch.object(MPU6050, "__init__", return_value=None)
    @patch.object(Microphone, "__init__", return_value=None)
    def test_rates_from_config(self, mock_mic, mock_mpu):
        group = B5SensorGroup(_config())
        self.assertAlmostEqual(group.accel_rate_hz, 100.0)
        self.assertAlmostEqual(group.mic_rate_hz, 10.0)

    @patch.object(MPU6050, "read_acceleration")
    @patch.object(Microphone, "read_rms")
    def test_collect_window_lengths(self, mock_rms: MagicMock,
                                     mock_accel: MagicMock):
        mock_accel.return_value = (0.0, 0.0, 1.0)
        mock_rms.return_value = 0.05
        group = B5SensorGroup(_config())
        accel, mic = group.collect_window(2.0)
        self.assertEqual(len(accel), 200)
        self.assertEqual(len(mic), 20)

    @patch.object(MPU6050, "read_acceleration")
    @patch.object(Microphone, "read_rms")
    def test_collect_window_values(self, mock_rms: MagicMock,
                                    mock_accel: MagicMock):
        mock_accel.return_value = (0.0, 0.0, 1.1)
        mock_rms.return_value = 0.05
        group = B5SensorGroup(_config())
        accel, mic = group.collect_window(1.0)
        self.assertAlmostEqual(accel[0][2], 1.1, places=2)
        self.assertAlmostEqual(mic[0], 0.05, places=2)