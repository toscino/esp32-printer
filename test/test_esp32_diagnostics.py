"""
test/test_esp32_diagnostics.py
Automated hardware diagnostics suite for Waveshare ESP32-S3 boards.
Run via:
    mpremote run test/test_esp32_diagnostics.py
"""

import time
import struct
from machine import Pin, I2C
import neopixel

print("==========================================")
print("  ESP32 Hardware Diagnostics & Self-Test  ")
print("==========================================")

# 1. Test NeoPixel Matrix on GPIO 14
print("\n[TEST 1] Testing WS2812 8x8 Matrix (GPIO 14)...")
try:
    np = neopixel.NeoPixel(Pin(14, Pin.OUT), 64)
    # Flash RGB
    for color in [(10, 0, 0), (0, 10, 0), (0, 0, 10), (0, 0, 0)]:
        for i in range(64):
            np[i] = color
        np.write()
        time.sleep(0.15)
    print("  [✓] WS2812 Matrix test passed!")
except Exception as e:
    print(f"  [✗] Matrix error: {e}")

# 2. Test I2C Bus & Scan
print("\n[TEST 2] Scanning I2C Bus (SDA=11, SCL=12)...")
try:
    i2c = I2C(0, scl=Pin(12), sda=Pin(11), freq=400000)
    devices = i2c.scan()
    print(f"  [✓] Detected devices: {[hex(d) for d in devices]}")

    if 0x6B in devices or 0x6A in devices:
        addr = 0x6B if 0x6B in devices else 0x6A
        print(f"\n[TEST 3] Testing QMI8658 IMU at {hex(addr)}...")
        # Auto-increment & configure ODR
        i2c.writeto_mem(addr, 0x02, b'\x60')
        i2c.writeto_mem(addr, 0x03, b'\x23')
        i2c.writeto_mem(addr, 0x08, b'\x03')
        time.sleep_ms(30)

        # Read temperature
        t_data = i2c.readfrom_mem(addr, 0x33, 2)
        temp_c = struct.unpack('<h', t_data)[0] / 256.0
        print(f"  [✓] Die Temperature: {temp_c:.1f} °C")

        # Read Accel
        a_data = i2c.readfrom_mem(addr, 0x35, 6)
        ax, ay, az = struct.unpack('<hhh', a_data)
        print(f"  [✓] Accelerometer: X={ax/4096.0:+.2f}g, Y={ay/4096.0:+.2f}g, Z={az/4096.0:+.2f}g")
    else:
        print("  [!] QMI8658 not found at 0x6B/0x6A")
except Exception as e:
    print(f"  [✗] I2C error: {e}")

print("\n==========================================")
print("  Diagnostics complete!                   ")
print("==========================================")
