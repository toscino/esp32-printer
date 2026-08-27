"""
experiments/snippets/color_wheel_test.py
Orientation & Matrix Wiring Diagnostic Tool

Displays distinct colors on all 4 edges and corners:
- Top Edge (Y=0): RED
- Right Edge (X=7): GREEN
- Bottom Edge (Y=7): BLUE
- Left Edge (X=0): YELLOW
- Center 4 LEDs: WHITE

Also prints live accelerometer readings with arrow direction indicators.

Run via mpremote:
    mpremote mount . run experiments/snippets/color_wheel_test.py
"""

import time
import math
from machine import I2C, Pin
import config
from matrix import LEDMatrix, hsv_to_rgb, RED, GREEN, BLUE, YELLOW, WHITE, OFF
from qmi8658 import QMI8658

def draw_diagnostic_frame(matrix):
    matrix.clear()
    
    # 1. Top Edge (y=0): RED
    for x in range(8):
        matrix.set_pixel(x, 0, (255, 0, 0))

    # 2. Right Edge (x=7): GREEN
    for y in range(8):
        matrix.set_pixel(7, y, (0, 255, 0))

    # 3. Bottom Edge (y=7): BLUE
    for x in range(8):
        matrix.set_pixel(x, 7, (0, 0, 255))

    # 4. Left Edge (x=0): YELLOW
    for y in range(8):
        matrix.set_pixel(0, y, (255, 200, 0))

    # 5. Center (x=3..4, y=3..4): WHITE
    for y in (3, 4):
        for x in (3, 4):
            matrix.set_pixel(x, y, (150, 150, 150))

    # 6. Specific Unique Corner Indicators (Brighter / distinct)
    matrix.set_pixel(0, 0, (255, 255, 255)) # Corner (0,0) is bright WHITE-RED
    
    matrix.show()

def draw_gravity_compass(matrix, angle_rad):
    """
    Renders a dynamic 360-degree color wheel / compass on the 8x8 matrix.
    GREEN is positioned at angle_rad (pointing straight UP against gravity).
    Opposite (DOWN) is RED.
    """
    cx, cy = 3.5, 3.5
    # Green is hue 0.33 (120 deg) in HSV
    # We want the angle_rad direction to map to GREEN hue
    GREEN_HUE = 0.333
    
    for y in range(8):
        for x in range(8):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt(dx * dx + dy * dy)
            
            # Pixel angle in radians
            pixel_angle = math.atan2(dy, dx)
            
            # Relative angular difference from the UP angle
            angle_diff = (pixel_angle - angle_rad) % (2.0 * math.pi)
            if angle_diff > math.pi:
                angle_diff -= 2.0 * math.pi  # -pi to +pi
                
            # Map angular offset: 0 diff = Green, pi diff = Red
            # Scale hue: angle_diff of 0 -> GREEN_HUE
            hue = (GREEN_HUE - (angle_diff / (2.0 * math.pi))) % 1.0
            
            # High saturation, slight center vignette
            val = min(1.0, 0.4 + dist * 0.15)
            r, g, b = hsv_to_rgb(hue, 1.0, val)
            
            # Highlight the outer tip that points UP in pure bright Green
            if dist > 2.2 and abs(angle_diff) < 0.35:
                matrix.set_pixel(x, y, (0, 255, 0))
            else:
                matrix.set_pixel(x, y, (r, g, b))
                
    matrix.show()

def main():
    print("==================================================")
    print("  ESP32-S3-Matrix: Gravity Compass (Green Stays UP)")
    print("==================================================")
    print("Rotate the board in your hands in a circle 360°.")
    print("The GREEN beam will rotate to always point straight UP!")
    print("Press Ctrl+C to stop.")
    print("==================================================")

    matrix = LEDMatrix(pin=config.PIN_MATRIX_LED, brightness=config.DEFAULT_BRIGHTNESS)
    i2c = I2C(config.I2C_BUS_ID, scl=Pin(config.PIN_I2C_SCL), sda=Pin(config.PIN_I2C_SDA))

    imu = QMI8658(i2c, address=config.QMI8658_DEFAULT_ADDR)

    smooth_angle = -math.pi / 2.0  # Start pointing up (-Y direction)
    last_print = time.ticks_ms()

    while True:
        ax, ay, az = imu.read_accel()
        
        # Calculate angle of gravity vector
        # With USB-C port UP:
        # Tilting gives the gravity direction in the board's 2D plane
        target_angle = math.atan2(-ay, -ax)

        # Smooth angle transitions (handles circular wraparound)
        diff = (target_angle - smooth_angle + math.pi) % (2.0 * math.pi) - math.pi
        smooth_angle += diff * 0.25

        # Render the gravity compass frame
        draw_gravity_compass(matrix, smooth_angle)

        now = time.ticks_ms()
        if time.ticks_diff(now, last_print) > 250:
            angle_deg = (smooth_angle * 180.0 / math.pi) % 360.0
            print(f"Accel: X={ax:+.2f}g, Y={ay:+.2f}g | Angle UP: {angle_deg:5.1f}°", end="\r")
            last_print = now

        time.sleep_ms(25)


if __name__ == "__main__":
    main()
