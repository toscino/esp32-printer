"""
src/drivers/ws2812.py
WS2812B 8x8 NeoPixel Matrix driver with GRB hardware mapping, brightness scaling, and font rendering.
"""

import time
from machine import Pin
import neopixel

# Standard Color Presets (R, G, B)
COLOR_OFF = (0, 0, 0)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_YELLOW = (255, 200, 0)
COLOR_CYAN = (0, 255, 255)
COLOR_MAGENTA = (255, 0, 255)
COLOR_ORANGE = (255, 80, 0)
COLOR_WHITE = (255, 255, 255)

# Minimal 5x7 Font Bitmap (0-9, A-F)
FONT_5X7 = {
    '0': [0x3E, 0x51, 0x49, 0x45, 0x3E],
    '1': [0x00, 0x42, 0x7F, 0x40, 0x00],
    '2': [0x42, 0x61, 0x51, 0x49, 0x46],
    '3': [0x21, 0x41, 0x45, 0x4B, 0x31],
    '4': [0x18, 0x14, 0x12, 0x7F, 0x10],
    '5': [0x27, 0x45, 0x45, 0x45, 0x39],
    '6': [0x3C, 0x4A, 0x49, 0x49, 0x30],
    '7': [0x01, 0x71, 0x09, 0x05, 0x03],
    '8': [0x36, 0x49, 0x49, 0x49, 0x36],
    '9': [0x06, 0x49, 0x49, 0x29, 0x1E],
    'A': [0x7E, 0x11, 0x11, 0x11, 0x7E],
    'B': [0x7F, 0x49, 0x49, 0x49, 0x36],
    'C': [0x3E, 0x41, 0x41, 0x41, 0x22],
    'D': [0x7F, 0x41, 0x41, 0x22, 0x1C],
    'E': [0x7F, 0x49, 0x49, 0x49, 0x41],
    'F': [0x7F, 0x09, 0x09, 0x09, 0x01],
}

class WS2812Matrix:
    def __init__(self, pin=14, num_leds=64, brightness=0.05):
        self.num_leds = num_leds
        self.brightness = brightness
        self.np = neopixel.NeoPixel(Pin(pin, Pin.OUT), num_leds)
        self.clear()

    def set_brightness(self, brightness: float):
        self.brightness = max(0.01, min(1.0, brightness))

    def _scale(self, color):
        """
        Apply global brightness scaling and map (R, G, B) to physical WS2812 (G, R, B) order.
        """
        r, g, b = color
        return (
            int(g * self.brightness),
            int(r * self.brightness),
            int(b * self.brightness)
        )

    def fill(self, color):
        scaled = self._scale(color)
        for i in range(self.num_leds):
            self.np[i] = scaled

    def clear(self):
        self.fill(COLOR_OFF)
        self.show()

    def show(self):
        self.np.write()

    def set_pixel(self, x, y, color):
        if 0 <= x < 8 and 0 <= y < 8:
            idx = y * 8 + x
            self.np[idx] = self._scale(color)

    def draw_char(self, char: str, color=COLOR_CYAN, offset_x=1, offset_y=0):
        """Draws a 5x7 character bitmap on the 8x8 matrix."""
        char_data = FONT_5X7.get(char.upper(), [0x3E, 0x41, 0x41, 0x41, 0x3E])
        start_x = max(0, offset_x)
        for col_idx, col_byte in enumerate(char_data):
            for row_idx in range(7):
                if (col_byte >> row_idx) & 1:
                    self.set_pixel(start_x + col_idx, offset_y + row_idx, color)

    def flash_char(self, char: str, color=COLOR_CYAN, count=3, on_ms=280, off_ms=140):
        """Flashes a character digit several times."""
        for _ in range(count):
            self.clear()
            self.draw_char(char, color)
            self.show()
            time.sleep_ms(on_ms)
            self.clear()
            self.show()
            time.sleep_ms(off_ms)
