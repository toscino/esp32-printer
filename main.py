"""
main.py
Interactive ESP32-S3-Matrix Demo:
- WS2812 8x8 RGB LED Matrix Control & Blinking
- QMI8658 6-Axis Accelerometer / Tilt Spirit Level
- Real-time Interactive Visuals

Run directly using mpremote:
    mpremote run main.py
"""

import time
import math
from machine import I2C, Pin
import config
from matrix import LEDMatrix, hsv_to_rgb, RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, ORANGE, WHITE, OFF
from qmi8658 import QMI8658

def scan_i2c(i2c):
    """Scan and print all detected I2C devices"""
    print("[I2C] Scanning bus...")
    devices = i2c.scan()
    if not devices:
        print("[I2C] No devices found!")
    else:
        print(f"[I2C] Found {len(devices)} device(s): {[hex(d) for d in devices]}")
    return devices

def demo_blink(matrix, count=3):
    """Blinks primary colors to verify all 64 LEDs are functional"""
    print("--- [TEST 1] LED Blink & Primary Color Check ---")
    colors = [RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, WHITE]
    for color in colors:
        matrix.fill(color)
        matrix.show()
        time.sleep(0.18)
        matrix.clear()
        matrix.show()
        time.sleep(0.08)

def demo_rainbow_sweep(matrix, duration_sec=3.0):
    """Smooth rainbow gradient sweep across the matrix"""
    print("--- [TEST 2] Rainbow Sweep ---")
    start = time.ticks_ms()
    offset = 0.0
    while time.ticks_diff(time.ticks_ms(), start) < duration_sec * 1000:
        matrix.rainbow_frame(offset)
        offset = (offset + 0.03) % 1.0
        time.sleep_ms(25)
    matrix.clear()
    matrix.show()

def demo_tilt_bubble(matrix, imu, duration_sec=None):
    """
    Tilt 'Spirit Level' Demo:
    Simulates a glowing physics ball / bubble on the 8x8 matrix.
    Tilting the board moves the ball smoothly across the display.
    Color is GREEN when flat, changing to YELLOW/RED when steeply tilted.
    """
    print("--- [DEMO 3] Accelerometer Tilt Level (Move the board!) ---")
    print("Tip: Press Ctrl+C in REPL to stop.")
    
    start = time.ticks_ms()
    
    # Low-pass filter smoothed position
    pos_x = 3.5
    pos_y = 3.5
    
    while True:
        if duration_sec and time.ticks_diff(time.ticks_ms(), start) > duration_sec * 1000:
            break

        # Read accelerometer
        ax, ay, az = imu.read_accel()
        
        # Calculate tilt magnitude
        tilt_mag = math.sqrt(ax * ax + ay * ay)
        
        # Target position from acceleration
        target_x, target_y = imu.read_tilt_coords(matrix.width, matrix.height)
        
        # Smooth motion with exponential moving average
        pos_x += (target_x - pos_x) * 0.35
        pos_y += (target_y - pos_y) * 0.35

        # Choose color based on tilt:
        # Near flat (< 0.15g) -> Green
        # Moderate tilt -> Yellow/Orange
        # High tilt -> Red/Purple
        if tilt_mag < 0.15:
            ball_color = GREEN
        elif tilt_mag < 0.45:
            ball_color = YELLOW
        elif tilt_mag < 0.8:
            ball_color = ORANGE
        else:
            ball_color = RED

        # Clear buffer
        matrix.clear()

        # Render 2x2 anti-aliased glowing dot around float coordinate (pos_x, pos_y)
        ix = int(pos_x)
        iy = int(pos_y)
        fx = pos_x - ix
        fy = pos_y - iy

        # Distribute light to 4 adjacent pixels for fluid sub-pixel motion
        weights = [
            (ix, iy, (1.0 - fx) * (1.0 - fy)),
            (ix + 1, iy, fx * (1.0 - fy)),
            (ix, iy + 1, (1.0 - fx) * fy),
            (ix + 1, iy + 1, fx * fy),
        ]

        for px, py, w in weights:
            if 0 <= px < matrix.width and 0 <= py < matrix.height and w > 0.05:
                # Scale color by weight
                pixel_col = (
                    int(ball_color[0] * w),
                    int(ball_color[1] * w),
                    int(ball_color[2] * w)
                )
                matrix.set_pixel(px, py, pixel_col)

        matrix.show()
        time.sleep_ms(20)

def main():
    print("==========================================")
    print("  ESP32-S3-Matrix MicroPython Starter")
    print("==========================================")

    # 1. Initialize 8x8 WS2812 LED Matrix (GPIO 14)
    print(f"[LED] Initializing 8x8 WS2812 Matrix on GPIO {config.PIN_MATRIX_LED}...")
    matrix = LEDMatrix(
        pin=config.PIN_MATRIX_LED,
        width=config.MATRIX_WIDTH,
        height=config.MATRIX_HEIGHT,
        brightness=config.DEFAULT_BRIGHTNESS
    )

    # 2. Run initial LED blink test
    demo_blink(matrix, count=2)
    demo_rainbow_sweep(matrix, duration_sec=1.5)

    # 3. Initialize I2C Bus & QMI8658 IMU (SDA=11, SCL=12)
    print(f"[I2C] Initializing I2C bus (SDA=GPIO {config.PIN_I2C_SDA}, SCL=GPIO {config.PIN_I2C_SCL})...")
    i2c = I2C(config.I2C_BUS_ID, scl=Pin(config.PIN_I2C_SCL), sda=Pin(config.PIN_I2C_SDA), freq=config.I2C_FREQ)
    scan_i2c(i2c)

    try:
        print("[IMU] Initializing QMI8658 6-Axis Accelerometer...")
        imu = QMI8658(i2c, address=config.QMI8658_DEFAULT_ADDR)
        ax, ay, az = imu.read_accel()
        print(f"[IMU] Ready! Initial Accel: X={ax:.2f}g, Y={ay:.2f}g, Z={az:.2f}g")
        print(f"[IMU] Die Temperature: {imu.read_temperature():.1f} °C")

        # 4. Run interactive tilt level demo
        demo_tilt_bubble(matrix, imu)

    except Exception as e:
        print(f"[ERROR] Failed to start IMU: {e}")
        print("[FALLBACK] Running continuous rainbow cycle instead...")
        offset = 0.0
        while True:
            matrix.rainbow_frame(offset)
            offset = (offset + 0.02) % 1.0
            time.sleep_ms(30)

if __name__ == "__main__":
    main()
