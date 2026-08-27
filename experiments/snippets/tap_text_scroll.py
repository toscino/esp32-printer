"""
experiments/snippets/tap_text_scroll.py
Tap & Shock Detection with Matrix Text Scrolling

Features:
- Monitors accelerometer for sharp tap / finger flick impulses.
- When tapped, flashes the LEDs and smoothly scrolls a message across the 8x8 matrix.
- Cycles through fun messages on each tap (e.g. "TAP #1", "ESP32-S3", "HI!", "READY").

Run via mpremote:
    mpremote mount . run experiments/snippets/tap_text_scroll.py
"""

import time
import math
from machine import I2C, Pin
import config
from matrix import LEDMatrix, RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, ORANGE, WHITE, OFF
from qmi8658 import QMI8658

MESSAGES = [
    ("HELLO!", CYAN),
    ("ESP32-S3", GREEN),
    ("TAP OK!", MAGENTA),
    ("READY", YELLOW),
    ("HI IAN!", ORANGE),
]

def main():
    print("==================================================")
    print("   Double-Tap Detection & Matrix Text Scroller   ")
    print("==================================================")
    print("Give the board a quick physical DOUBLE TAP (tap-tap)!")
    print("A double-tap will trigger a flash and scrolling text.")
    print("Press Ctrl+C to stop.")
    print("==================================================")

    matrix = LEDMatrix(pin=config.PIN_MATRIX_LED, brightness=config.DEFAULT_BRIGHTNESS)
    i2c = I2C(config.I2C_BUS_ID, scl=Pin(config.PIN_I2C_SCL), sda=Pin(config.PIN_I2C_SDA))
    imu = QMI8658(i2c, address=config.QMI8658_DEFAULT_ADDR)

    tap_count = 0
    msg_index = 0

    # Initial prompt
    matrix.scroll_text("DOUBLE TAP", color=CYAN, speed_ms=40)

    # Idle breathing dot variables
    phase = 0.0

    while True:
        # Check for physical DOUBLE TAP (requires two sharp impulses between 70ms and 450ms)
        if imu.detect_double_tap(threshold=0.95, min_interval_ms=70, max_interval_ms=450):
            tap_count += 1
            text, color = MESSAGES[msg_index % len(MESSAGES)]
            msg_index += 1

            print(f"\n[💥 DOUBLE-TAP #{tap_count} DETECTED!] Scrolling: '{text}'")

            # Quick double-flash response
            for _ in range(2):
                matrix.fill(WHITE)
                matrix.show()
                time.sleep(0.06)
                matrix.clear()
                matrix.show()
                time.sleep(0.06)

            # Smoothly scroll text across 8x8 matrix
            matrix.scroll_text(text, color=color, speed_ms=45)
            
            # Reset idle phase
            phase = 0.0


        # While idle: Show a gentle breathing center dot
        matrix.clear()
        brightness_factor = (math.sin(phase) + 1.0) * 0.5  # 0.0 to 1.0
        r = int(0 * brightness_factor)
        g = int(120 * brightness_factor)
        b = int(255 * brightness_factor)
        
        for cy in (3, 4):
            for cx in (3, 4):
                matrix.set_pixel(cx, cy, (r, g, b))
        matrix.show()

        phase += 0.12
        time.sleep_ms(25)

if __name__ == "__main__":
    main()
