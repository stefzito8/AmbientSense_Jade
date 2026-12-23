"""MPU-6050 (GY-521) accelerometer + gyroscope driver."""
from src.hal import smbus2

MPU_ADDR = 0x68
REG_PWR_MGMT_1 = 0x6B
REG_ACCEL_XOUT_H = 0x3B
ACCEL_LSB_PER_G = 16384.0
GYRO_LSB_PER_DPS = 131.0


def _s16(hi: int, lo: int) -> int:
    v = (hi << 8) | lo
    return v - 0x10000 if v & 0x8000 else v


class MPU6050:
    def __init__(self, bus_number: int = 1):
        self._bus = smbus2.SMBus(bus_number)
        self._bus.write_byte_data(MPU_ADDR, REG_PWR_MGMT_1, 0x00)  # wake

    def read_acceleration(self):
        """Return (ax, ay, az) in g."""
        raw = self._bus.read_i2c_block_data(MPU_ADDR, REG_ACCEL_XOUT_H, 14)
        return (
            _s16(raw[0], raw[1]) / ACCEL_LSB_PER_G,
            _s16(raw[2], raw[3]) / ACCEL_LSB_PER_G,
            _s16(raw[4], raw[5]) / ACCEL_LSB_PER_G,
        )

    def read_gyro(self):
        """Return (gx, gy, gz) in deg/s."""
        raw = self._bus.read_i2c_block_data(MPU_ADDR, REG_ACCEL_XOUT_H, 14)
        return (
            _s16(raw[8], raw[9]) / GYRO_LSB_PER_DPS,
            _s16(raw[10], raw[11]) / GYRO_LSB_PER_DPS,
            _s16(raw[12], raw[13]) / GYRO_LSB_PER_DPS,
        )

    def close(self) -> None:
        self._bus.close()