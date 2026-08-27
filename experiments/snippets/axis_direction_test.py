"""
experiments/snippets/axis_direction_test.py
Explicit 4-Direction Axis Verification Tool for Waveshare ESP32-S3-Matrix

Tests all 4 directions independently with distinct colors and live console labels:
- FLAT / LEVEL : Center 4 LEDs light WHITE
- Tilt UP (raise USB-C top)  : Top row lights GREEN  [▲ UP]
- Tilt DOWN (raise bottom)   : Bottom row lights BLUE [▼ DOWN]
- Tilt LEFT (raise left)     : Left col lights YELLOW [◄ LEFT]
- Tilt RIGHT (raise right)   : Right col lights RED   [► RIGHT]

Run via mpremote:
    mpremote mount . run experiments/snippets/axis_direction_test.py
"""

import time
import struct
import math
import sys
from machine import Pin, I2C
import neopixel

# Ensure imports work in all mount environments
for p in ('/remote', '.', ''):
    if p not in sys.path:
        sys.path.insert(0, p)

# Hardware Pins
PIN_LED = 14
NUM_LEDS = 64
PIN_SDA = 11
PIN_SCL = 12
I2C_ADDR = 0x6B
BRIGHTNESS = 0.06

# WS2812 GRB Hardware Color Mapping
def make_grb(r, g, b):
    return (int(g * BRIGHTNESS), int(r * BRIGHTNESS), int(b * BRIGHTNESS))

OFF = (0, 0, 0)
RED = make_grb(255, 0, 0)
GREEN = make_grb(0, 255, 0)
BLUE = make_grb(0, 0, 255)
YELLOW = make_grb(255, 200, 0)
WHITE = make_grb(255, 255, 255)

# Initialize NeoPixel Matrix
np = neopixel.NeoPixel(Pin(PIN_LED, Pin.OUT), NUM_LEDS)

def set_pixel(x, y, color):
    if 0 <= x < 8 and 0 <= y < 8:
        # Standard row-major coordinate: (0,0) Top-Left, (7,7) Bottom-Right
        idx = y * 8 + x
        np[idx] = color

def clear_matrix():
    for i in range(NUM_LEDS):
        np[i] = OFF

def show_matrix():
    np.write()

# Initialize QMI8658 IMU
i2c = I2C(0, scl=Pin(PIN_SCL), sda=Pin(PIN_SDA), freq=400000)
devices = i2c.scan()
addr = 0x6B if 0x6B in devices else 0x6A

# Auto-increment (0x02 = 0x60), Accel 500Hz (0x03 = 0x23), Enable (0x08 = 0x03)
i2c.writeto_mem(addr, 0x02, b'\x60')
i2c.writeto_mem(addr, 0x03, b'\x23')
i2c.writeto_mem(addr, 0x08, b'\x03')
time.sleep_ms(30)

def read_accel():
    data = i2c.readfrom_mem(addr, 0x35, 6)
    ax, ay, az = struct.unpack('<hhh', data)
    # ±8g range (4096 LSB/g)
    return (ax / 4096.0, ay / 4096.0, az / 4096.0)

def main():
    print("\n" + "=" * 52)
    print("       4-Way Axis & Tilt Direction Tester          ")
    print("=" * 52)
    print("Hold board with USB-C pointing UP (North / 12 o'clock):")
    print("  ● FLAT / LEVEL  -> Center 4 LEDs light WHITE")
    print("  ▲ Tilt UP       -> Top row lights GREEN  [Raise USB-C]")
    print("  ▼ Tilt DOWN     -> Bottom row lights BLUE [Raise Bottom]")
    print("  ◄ Tilt LEFT     -> Left column lights YELLOW [Raise Left]")
    print("  ► Tilt RIGHT    -> Right column lights RED   [Raise Right]")
    print("=" * 52 + "\n")

    THRESHOLD = 0.22  # Tilt threshold in g (~12 degrees)
    last_print = time.ticks_ms()

    while True:
        ax, ay, az = read_accel()
        clear_matrix()

        directions = []

        # Pitch (Forward/Back): ax
        # Tilt UP (USB-C raised): ax > +THRESHOLD -> Top row GREEN
        if ax > THRESHOLD:
            directions.append("▲ UP (GREEN)")
            for x in range(8):
                set_pixel(x, 0, GREEN)
        elif ax < -THRESHOLD:
            directions.append("▼ DOWN (BLUE)")
            for x in range(8):
                set_pixel(x, 7, BLUE)

        # Roll (Left/Right): ay
        # Tilt LEFT (Left edge raised): ay is negative / bank left
        if ay < -THRESHOLD:
            directions.append("◄ LEFT (YELLOW)")
            for y in range(8):
                set_pixel(0, y, YELLOW)
        elif ay > THRESHOLD:
            directions.append("► RIGHT (RED)")
            for y in range(8):
                set_pixel(7, y, RED)

        # Flat / Level
        if not directions:
            directions.append("● FLAT / LEVEL (WHITE)")
            for cy in (3, 4):
                for cx in (3, 4):
                    set_pixel(cx, cy, WHITE)

        show_matrix()

        now = time.ticks_ms()
        if time.ticks_diff(now, last_print) > 150:
            status_str = " + ".join(directions)
            print(f"Accel: X={ax:+.2f}g | Y={ay:+.2f}g | Z={az:+.2f}g | {status_str:<30}", end="\r")
            last_print = now

        time.sleep_ms(25)

if __name__ == "__main__":
    main()
