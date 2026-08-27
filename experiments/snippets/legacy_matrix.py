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
        """
        Apply global brightness scaling and map (R, G, B) to physical (G, R, B) hardware order.
        """
        r, g, b = color
        return (
            int(g * self.brightness),
            int(r * self.brightness),
            int(b * self.brightness)
        )


    def xy_to_index(self, x, y):
        """
        Maps user 2D (x, y) coordinates to physical NeoPixel index.
        Calibrated for Waveshare ESP32-S3-Matrix with USB-C as TOP:
        - (0, 0) = Top-Left
        - (7, 0) = Top-Right
        - (7, 7) = Bottom-Right
        - (0, 7) = Bottom-Left
        """
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return None
            
        rx = x
        ry = y

        if self.serpentine:
            if ry % 2 == 1:
                return (ry * self.width) + (self.width - 1 - rx)
        return (ry * self.width) + rx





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

    def draw_char(self, char, offset_x=0, color=WHITE):

        """
        Draws a 5x7 ASCII character onto the matrix with an X offset.
        Returns the width of the character in pixels (5 + 1 spacing = 6).
        """
        char_data = FONT_5X7.get(char.upper(), FONT_5X7.get('?', [0x00]*5))
        for col_idx, col_byte in enumerate(char_data):
            px = offset_x + col_idx
            if 0 <= px < self.width:
                for row_idx in range(7):
                    py = row_idx + 1  # 1px top margin on 8px height
                    if (col_byte >> row_idx) & 1:
                        self.set_pixel(px, py, color)
        return len(char_data) + 1

    def scroll_text(self, text, color=CYAN, speed_ms=45, loop_count=1):
        """
        Smoothly scrolls a text string across the 8x8 matrix from right to left.
        """
        # Calculate total text pixel width
        total_pixels = sum(len(FONT_5X7.get(c.upper(), [0]*5)) + 1 for c in text)
        
        for _ in range(loop_count):
            # Scroll from off-screen right (width) to off-screen left (-total_pixels)
            for offset in range(self.width, -total_pixels, -1):
                self.clear()
                curr_x = offset
                for char in text:
                    self.draw_char(char, curr_x, color)
                    curr_x += len(FONT_5X7.get(char.upper(), [0]*5)) + 1
                self.show()
                time.sleep_ms(speed_ms)
        self.clear()
        self.show()


# Minimalist 5x7 ASCII Font Bitmap Table (columns MSB -> bottom, LSB -> top)
FONT_5X7 = {
    ' ': [0x00, 0x00, 0x00],
    '!': [0x5F, 0x00],
    '?': [0x01, 0x59, 0x09, 0x06],
    '.': [0x40, 0x00],
    ',': [0x80, 0x60],
    '-': [0x08, 0x08, 0x08],
    '+': [0x08, 0x1C, 0x08],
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
    'G': [0x3E, 0x41, 0x49, 0x49, 0x7A],
    'H': [0x7F, 0x08, 0x08, 0x08, 0x7F],
    'I': [0x00, 0x41, 0x7F, 0x41, 0x00],
    'J': [0x20, 0x40, 0x41, 0x3F, 0x01],
    'K': [0x7F, 0x08, 0x14, 0x22, 0x41],
    'L': [0x7F, 0x40, 0x40, 0x40, 0x40],
    'M': [0x7F, 0x02, 0x04, 0x02, 0x7F],
    'N': [0x7F, 0x04, 0x08, 0x10, 0x7F],
    'O': [0x3E, 0x41, 0x41, 0x41, 0x3E],
    'P': [0x7F, 0x09, 0x09, 0x09, 0x06],
    'Q': [0x3E, 0x41, 0x51, 0x21, 0x5E],
    'R': [0x7F, 0x09, 0x19, 0x29, 0x46],
    'S': [0x46, 0x49, 0x49, 0x49, 0x31],
    'T': [0x01, 0x01, 0x7F, 0x01, 0x01],
    'U': [0x3F, 0x40, 0x40, 0x40, 0x3F],
    'V': [0x1F, 0x20, 0x40, 0x20, 0x1F],
    'W': [0x7F, 0x20, 0x18, 0x20, 0x7F],
    'X': [0x63, 0x14, 0x08, 0x14, 0x63],
    'Y': [0x07, 0x08, 0x70, 0x08, 0x07],
    'Z': [0x61, 0x51, 0x49, 0x45, 0x43],
}

