"""
src/drivers/qmi8658.py
Driver for QMI8658 6-Axis IMU (Accelerometer + Gyroscope) on Waveshare ESP32-S3 boards.
"""

import time
import struct
import math
from machine import I2C, Pin

REG_WHO_AM_I = 0x00
REG_CTRL1 = 0x02
REG_CTRL2 = 0x03
REG_CTRL3 = 0x04
REG_CTRL5 = 0x06
REG_CTRL7 = 0x08
REG_TEMP_L = 0x33
REG_AX_L = 0x35
REG_GX_L = 0x3B

class QMI8658:
    def __init__(self, i2c: I2C, address=0x6B):
        self.i2c = i2c
        self.address = address
        self._detect_and_init()
        self._last_g_mag = 1.0
        self._first_tap_time = 0
        self._last_trigger_time = 0

    def _detect_and_init(self):
        devices = self.i2c.scan()
        if self.address not in devices:
            alt = 0x6A if self.address == 0x6B else 0x6B
            if alt in devices:
                self.address = alt
            else:
                raise RuntimeError(f"QMI8658 not detected on I2C bus: {[hex(d) for d in devices]}")

        # 0x02 (CTRL1): Enable register address auto-increment
        self.i2c.writeto_mem(self.address, REG_CTRL1, b'\x60')
        # 0x03 (CTRL2): Accel ±8g range (0x20) + 500Hz ODR (0x03) -> 0x23
        self.i2c.writeto_mem(self.address, REG_CTRL2, b'\x23')
        # 0x04 (CTRL3): Gyro ±512dps (0x50) + 500Hz ODR (0x03) -> 0x53
        self.i2c.writeto_mem(self.address, REG_CTRL3, b'\x53')
        # 0x06 (CTRL5): Enable low-pass filter
        self.i2c.writeto_mem(self.address, REG_CTRL5, b'\x55')
        # 0x08 (CTRL7): Enable Accel and Gyro sensors
        self.i2c.writeto_mem(self.address, REG_CTRL7, b'\x03')
        time.sleep_ms(30)

    def read_temperature(self) -> float:
        data = self.i2c.readfrom_mem(self.address, REG_TEMP_L, 2)
        raw = struct.unpack('<h', data)[0]
        return raw / 256.0

    def read_accel(self) -> tuple:
        """Returns acceleration (ax, ay, az) in units of g."""
        data = self.i2c.readfrom_mem(self.address, REG_AX_L, 6)
        raw_x, raw_y, raw_z = struct.unpack('<hhh', data)
        return (raw_x / 4096.0, raw_y / 4096.0, raw_z / 4096.0)

    def read_gyro(self) -> tuple:
        """Returns angular rate (gx, gy, gz) in degrees per second (dps)."""
        data = self.i2c.readfrom_mem(self.address, REG_GX_L, 6)
        raw_x, raw_y, raw_z = struct.unpack('<hhh', data)
        return (raw_x / 64.0, raw_y / 64.0, raw_z / 64.0)

    def detect_double_tap(self, threshold=0.95, min_interval_ms=70, max_interval_ms=450) -> bool:
        """Detects physical double tap on the board."""
        now = time.ticks_ms()
        if time.ticks_diff(now, self._last_trigger_time) < 500:
            return False

        ax, ay, az = self.read_accel()
        current_mag = math.sqrt(ax * ax + ay * ay + az * az)
        delta_g = abs(current_mag - self._last_g_mag)
        self._last_g_mag = current_mag

        if delta_g > threshold:
            if self._first_tap_time > 0:
                elapsed = time.ticks_diff(now, self._first_tap_time)
                if min_interval_ms <= elapsed <= max_interval_ms:
                    self._first_tap_time = 0
                    self._last_trigger_time = now
                    return True
                elif elapsed > max_interval_ms:
                    self._first_tap_time = now
            else:
                self._first_tap_time = now

        if self._first_tap_time > 0 and time.ticks_diff(now, self._first_tap_time) > max_interval_ms:
            self._first_tap_time = 0

        return False
