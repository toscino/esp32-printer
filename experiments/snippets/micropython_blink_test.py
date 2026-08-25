"""
experiments/snippets/micropython_blink_test.py
Minimal standalone script to test NeoPixels on GPIO 14.

Run via mpremote:
    mpremote run experiments/snippets/micropython_blink_test.py
"""

import time
import neopixel
from machine import Pin

# ESP32-S3-Matrix RGB data line
PIN_LED = 14
NUM_LEDS = 64

np = neopixel.NeoPixel(Pin(PIN_LED, Pin.OUT), NUM_LEDS)

# Keep brightness low (15%)
RED   = (35, 0, 0)
GREEN = (0, 35, 0)
BLUE  = (0, 0, 35)
OFF   = (0, 0, 0)

print("Running minimal NeoPixel blink test...")

for color in [RED, GREEN, BLUE]:
    np.fill(color)
    np.write()
    time.sleep(0.5)
    np.fill(OFF)
    np.write()
    time.sleep(0.2)

print("Done! Turning off LEDs.")
np.fill(OFF)
np.write()
