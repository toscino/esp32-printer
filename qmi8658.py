"""
qmi8658.py
MicroPython driver for the QMI8658 / QMI8658C 6-Axis IMU (Accelerometer + Gyroscope)
Onboard sensor on the Waveshare ESP32-S3-Matrix (I2C: SDA=11, SCL=12, Addr=0x6B/0x6A)
"""

import time
import math
import struct
from machine import I2C, Pin

# QMI8658 Register Map
REG_WHO_AM_I   = 0x00
REG_REVISION   = 0x01
REG_CTRL1      = 0x02
REG_CTRL2      = 0x03  # Accel Settings
REG_CTRL3      = 0x04  # Gyro Settings
REG_CTRL5      = 0x06  # Low-pass filter settings
REG_CTRL7      = 0x08  # Enable Sensors
REG_STATUS0    = 0x2E
REG_AX_L       = 0x35  # Accel data start (6 bytes: X, Y, Z)
REG_GX_L       = 0x3B  # Gyro data start (6 bytes: X, Y, Z)
REG_TEMP_L     = 0x33  # Temperature data (2 bytes)

# Scale factors for Accel (at ±2g: 16384 LSB/g; at ±8g: 4096 LSB/g)
ACCEL_SCALE_2G = 16384.0
ACCEL_SCALE_4G = 8192.0
ACCEL_SCALE_8G = 4096.0
ACCEL_SCALE_16G = 2048.0

# Scale factors for Gyro (at ±512 dps: 64 LSB/(deg/s); at ±1024 dps: 32 LSB/(deg/s))
GYRO_SCALE_512DPS = 64.0
GYRO_SCALE_1024DPS = 32.0


class QMI8658:
    def __init__(self, i2c: I2C, address=0x6B):
        self.i2c = i2c
        self.address = address
        self.accel_scale = ACCEL_SCALE_8G
        self.gyro_scale = GYRO_SCALE_512DPS
        
        # Check and auto-detect address if needed
        self._detect_sensor()
        self._init_sensor()

    def _detect_sensor(self):
        """Scans bus or checks 0x6B / 0x6A"""
        devices = self.i2c.scan()
        if self.address not in devices:
            # Try alternate address 0x6A
            alt_addr = 0x6A if self.address == 0x6B else 0x6B
            if alt_addr in devices:
                self.address = alt_addr
            else:
                raise RuntimeError(
                    f"QMI8658 not found at 0x6B or 0x6A. Detected I2C devices: {[hex(d) for d in devices]}"
                )

    def _write_reg(self, reg, value):
        self.i2c.writeto_mem(self.address, reg, bytes([value]))

    def _read_reg(self, reg, length=1):
        return self.i2c.readfrom_mem(self.address, reg, length)

    def _init_sensor(self):
        who_am_i = self._read_reg(REG_WHO_AM_I, 1)[0]
        # QMI8658 WHO_AM_I is typically 0x05
        if who_am_i != 0x05:
            print(f"[QMI8658] Warning: WHO_AM_I returned {hex(who_am_i)} (expected 0x05)")

        # CTRL1: 0x60 -> Serial interface address auto-increment enabled
        self._write_reg(REG_CTRL1, 0x60)

        # CTRL2: Accel configured for ±8g range, 500Hz ODR (0x23)
        # aFS: 8g (bit 6:4 = 010 -> 0x20), aODR: 500Hz (bit 3:0 = 0011 -> 0x03)
        self._write_reg(REG_CTRL2, 0x23)
        self.accel_scale = ACCEL_SCALE_8G

        # CTRL3: Gyro configured for ±512dps range, 500Hz ODR (0x53)
        self._write_reg(REG_CTRL3, 0x53)
        self.gyro_scale = GYRO_SCALE_512DPS

        # CTRL5: Enable low-pass filtering for both Accel and Gyro
        self._write_reg(REG_CTRL5, 0x55)

        # CTRL7: Enable both Accelerometer and Gyroscope (0x03)
        self._write_reg(REG_CTRL7, 0x03)
        time.sleep_ms(20)

    def read_raw(self):
        """
        Reads raw 12-byte block containing Accel (6 bytes) and Gyro (6 bytes)
        Returns: (ax, ay, az, gx, gy, gz) as raw signed 16-bit integers
        """
        data = self._read_reg(REG_AX_L, 12)
        ax, ay, az, gx, gy, gz = struct.unpack('<hhhhhh', data)
        return (ax, ay, az, gx, gy, gz)

    def read_accel(self):
        """
        Returns acceleration in g's: (accel_x, accel_y, accel_z)
        """
        data = self._read_reg(REG_AX_L, 6)
        ax, ay, az = struct.unpack('<hhh', data)
        return (ax / self.accel_scale, ay / self.accel_scale, az / self.accel_scale)

    def read_gyro(self):
        """
        Returns angular velocity in deg/sec: (gyro_x, gyro_y, gyro_z)
        """
        data = self._read_reg(REG_GX_L, 6)
        gx, gy, gz = struct.unpack('<hhh', data)
        return (gx / self.gyro_scale, gy / self.gyro_scale, gz / self.gyro_scale)

    def read_temperature(self):
        """
        Returns internal die temperature in °C
        """
        data = self._read_reg(REG_TEMP_L, 2)
        raw_temp = struct.unpack('<h', data)[0]
        return raw_temp / 256.0

    def read_tilt(self):
        """
        Calculates pitch and roll angles in degrees.
        Returns: (pitch_deg, roll_deg)
        """
        ax, ay, az = self.read_accel()
        pitch = math.atan2(ay, math.sqrt(ax * ax + az * az)) * (180.0 / math.pi)
        roll = math.atan2(-ax, az) * (180.0 / math.pi)
        return (pitch, roll)

    def read_tilt_coords(self, matrix_width=8, matrix_height=8):
        """
        Maps current tilt directly to a float coordinate (x, y) on the matrix grid.
        Center (flat) is (3.5, 3.5).
        Returns: (pos_x, pos_y) clamped within 0.0 to (width-1), 0.0 to (height-1)
        """
        ax, ay, _ = self.read_accel()
        # Scale factor: ~0.5g tilt moves from center (3.5) to edge (0 or 7)
        # Invert axes based on standard board mounting orientation
        center_x = (matrix_width - 1) / 2.0
        center_y = (matrix_height - 1) / 2.0
        
        target_x = center_x + (ax * 5.0)
        target_y = center_y - (ay * 5.0)

        clamped_x = max(0.0, min(float(matrix_width - 1), target_x))
        clamped_y = max(0.0, min(float(matrix_height - 1), target_y))
        return (clamped_x, clamped_y)
