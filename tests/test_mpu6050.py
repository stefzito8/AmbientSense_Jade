from unittest import TestCase
from unittest.mock import patch, MagicMock

from src.hal import smbus2
from src.input.mpu6050 import MPU6050


class TestMPU6050(TestCase):

    @patch.object(smbus2, "SMBus")
    def test_bus_configuration(self, mock_smbus: MagicMock):
        MPU6050(bus_number=1)
        mock_smbus.assert_called_once_with(1)

    @patch.object(smbus2, "SMBus")
    def test_chip_wakeup_on_init(self, mock_smbus: MagicMock):
        MPU6050(bus_number=1)
        bus = mock_smbus.return_value
        bus.write_byte_data.assert_called_once_with(0x68, 0x6B, 0x00)

    @patch.object(smbus2, "SMBus")
    def test_read_acceleration_flat_1g(self, mock_smbus: MagicMock):
        # az = 16384 = 0x4000 (big-endian) → 1.0 g
        mock_smbus.return_value.read_i2c_block_data.return_value = [
            0, 0,    # ax
            0, 0,    # ay
            0x40, 0x00,  # az
            0, 0,    # temp
            0, 0, 0, 0, 0, 0,  # gyro
        ]
        mpu = MPU6050(bus_number=1)
        ax, ay, az = mpu.read_acceleration()
        self.assertAlmostEqual(ax, 0.0, places=3)
        self.assertAlmostEqual(ay, 0.0, places=3)
        self.assertAlmostEqual(az, 1.0, places=3)

    @patch.object(smbus2, "SMBus")
    def test_read_acceleration_impulse(self, mock_smbus: MagicMock):
        # az = 1.1 g → 18022 = 0x4666
        mock_smbus.return_value.read_i2c_block_data.return_value = [
            0, 0,
            0, 0,
            0x46, 0x66,
            0, 0,
            0, 0, 0, 0, 0, 0,
        ]
        mpu = MPU6050(bus_number=1)
        _, _, az = mpu.read_acceleration()
        self.assertAlmostEqual(az, 1.1, places=2)