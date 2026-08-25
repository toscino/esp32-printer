"""
experiments/snippets/micropython_i2c_scan.py
I2C bus scanner for ESP32-S3-Matrix (SDA=11, SCL=12)

Run via mpremote:
    mpremote run experiments/snippets/micropython_i2c_scan.py
"""

from machine import I2C, Pin

# Waveshare ESP32-S3-Matrix standard I2C pins
i2c = I2C(0, scl=Pin(12), sda=Pin(11), freq=400000)

print("Scanning I2C bus (SDA=GPIO 11, SCL=GPIO 12)...")
devices = i2c.scan()

if not devices:
    print("No I2C devices found! Check pin wiring or board power.")
else:
    print(f"Found {len(devices)} device(s):")
    for d in devices:
        name = ""
        if d == 0x6B or d == 0x6A:
            name = " -> QMI8658 6-Axis IMU"
        print(f" - Decimal: {d:3d} | Hex: {hex(d)}{name}")
