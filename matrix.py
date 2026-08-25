"""
matrix.py
Helper driver for the 8x8 WS2812 RGB LED Matrix on ESP32-S3-Matrix
"""

import time
import neopixel
from machine import Pin
import config

# Standard Color Presets (R, G, B)
OFF     = (0, 0, 0)
RED     = (255, 0, 0)
GREEN   = (0, 255, 0)
BLUE    = (0, 0, 255)
YELLOW  = (255, 200, 0)
CYAN    = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE  = (255, 80, 0)
PURPLE  = (160, 0, 255)
WHITE   = (255, 255, 255)

def hsv_to_rgb(h, s, v):
    """
    Converts HSV color (h: 0.0-1.0, s: 0.0-1.0, v: 0.0-1.0) to (r, g, b) 0-255
    """
    if s == 0.0:
        val = int(v * 255)
        return (val, val, val)
    i = int(h * 6.0)
    f = (h * 6.0) - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    i %= 6
    if i == 0: r, g, b = v, t, p
    elif i == 1: r, g, b = q, v, p
    elif i == 2: r, g, b = p, v, t
    elif i == 3: r, g, b = p, q, v
    elif i == 4: r, g, b = t, p, v
    else: r, g, b = v, p, q
    return (int(r * 255), int(g * 255), int(b * 255))


class LEDMatrix:
    def __init__(self, pin=config.PIN_MATRIX_LED, width=config.MATRIX_WIDTH, height=config.MATRIX_HEIGHT, brightness=config.DEFAULT_BRIGHTNESS):
        self.width = width
        self.height = height
        self.num_leds = width * height
        self.brightness = brightness
        self.serpentine = config.MATRIX_SERPENTINE
        self.np = neopixel.NeoPixel(Pin(pin, Pin.OUT), self.num_leds)
        self.clear()

    def set_brightness(self, b):
        """Set brightness factor between 0.0 and 1.0"""
        self.brightness = max(0.0, min(1.0, b))

    def _scale(self, color):
        """Apply global brightness scaling to (r, g, b)"""
        r, g, b = color
        return (
            int(r * self.brightness),
            int(g * self.brightness),
            int(b * self.brightness)
        )

    def xy_to_index(self, x, y):
        """Maps 2D (x, y) coordinates to 1D NeoPixel buffer index"""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return None
        if self.serpentine:
            if y % 2 == 1:
                return (y * self.width) + (self.width - 1 - x)
        return (y * self.width) + x

    def set_pixel(self, x, y, color):
        """Set color of a single pixel at (x, y)"""
        idx = self.xy_to_index(x, y)
        if idx is not None:
            self.np[idx] = self._scale(color)

    def set_index(self, index, color):
        """Set color by raw 1D LED index (0-63)"""
        if 0 <= index < self.num_leds:
            self.np[index] = self._scale(color)

    def fill(self, color):
        """Fill all LEDs with a single color"""
        scaled = self._scale(color)
        self.np.fill(scaled)

    def clear(self):
        """Turn off all LEDs"""
        self.np.fill((0, 0, 0))

    def show(self):
        """Write buffer to physical WS2812 LEDs"""
        self.np.write()

    def blink(self, color=BLUE, count=3, delay_sec=0.15):
        """Quick flash test"""
        for _ in range(count):
            self.fill(color)
            self.show()
            time.sleep(delay_sec)
            self.clear()
            self.show()
            time.sleep(delay_sec)

    def rainbow_frame(self, offset=0.0):
        """Generate a single rainbow gradient frame across the 8x8 matrix"""
        for y in range(self.height):
            for x in range(self.width):
                hue = (offset + (x + y) / 16.0) % 1.0
                color = hsv_to_rgb(hue, 1.0, 1.0)
                self.set_pixel(x, y, color)
        self.show()
