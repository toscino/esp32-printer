"""
experiments/snippets/micropython_color_tilt.py
Direct Accel-to-Color mapper:
Tilting X changes Red, Y changes Green, Z changes Blue across the 8x8 matrix.

Run via mpremote:
    mpremote run experiments/snippets/micropython_color_tilt.py
"""

import time
from machine import I2C, Pin
from matrix import LEDMatrix
from qmi8658 import QMI8658
import config

matrix = LEDMatrix(pin=config.PIN_MATRIX_LED, brightness=0.2)
i2c = I2C(config.I2C_BUS_ID, scl=Pin(config.PIN_I2C_SCL), sda=Pin(config.PIN_I2C_SDA))
imu = QMI8658(i2c, address=config.QMI8658_DEFAULT_ADDR)

print("Mapping Accel (X, Y, Z) -> (R, G, B) on matrix...")
print("Tilt the board to change colors! Press Ctrl+C to stop.")

try:
    while True:
        ax, ay, az = imu.read_accel()
        
        # Map acceleration (-1g..+1g) to 0..255
        r = int(max(0, min(255, (ax + 1.0) * 127.5)))
        g = int(max(0, min(255, (ay + 1.0) * 127.5)))
        b = int(max(0, min(255, (az + 1.0) * 127.5)))

        matrix.fill((r, g, b))
        matrix.show()
        time.sleep_ms(30)
except KeyboardInterrupt:
    matrix.clear()
    matrix.show()
    print("Stopped.")
