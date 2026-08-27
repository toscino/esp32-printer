"""
config.py
Hardware pin definitions and configuration for ESP32-S3-Matrix
"""

from machine import Pin

# ==========================================
# 8x8 WS2812 RGB LED Matrix Configuration
# ==========================================
# Waveshare ESP32-S3-Matrix uses GPIO 14 for the NeoPixel data line
PIN_MATRIX_LED = 14
MATRIX_WIDTH = 8
MATRIX_HEIGHT = 8
MATRIX_NUM_LEDS = 64
DEFAULT_BRIGHTNESS = 0.05  # 5% brightness (soft on the eyes, saving power)

# Matrix rotation (0, 90, 180, 270 degrees)
# 90 degrees aligns coordinates so (0,0) is Top-Left with USB-C pointing UP
MATRIX_ROTATION = 90
MATRIX_SERPENTINE = False

# ==========================================
# QMI8658 6-Axis IMU (Accelerometer + Gyro)
# ==========================================
PIN_I2C_SDA = 11
PIN_I2C_SCL = 12
I2C_BUS_ID = 0
I2C_FREQ = 400000          # 400 kHz Fast-mode I2C
QMI8658_DEFAULT_ADDR = 0x6B # Primary I2C address (0x6A if SA0 low)

# Axis Alignment & Physics Simulation
# Calibrated for USB-C pointing UP:
# - X axis = Left / Right
# - Y axis = Top / Bottom
SWAP_ACCEL_XY = True
INVERT_ACCEL_X = True
INVERT_ACCEL_Y = True
ACCEL_SENSITIVITY = 5.0    # Higher = more responsive to slight tilt

# "bubble" = spirit bubble floats to the highest raised edge
# "marble" = ball falls to the lowest tilted edge
PHYSICS_MODE = "bubble"




# ==========================================
# Wi-Fi & Network Printer Config (Future)
# ==========================================
try:
    from secrets import WIFI_SSID, WIFI_PASSWORD, PRINTER_IP, PRINTER_PORT, IMAGE_URL
except ImportError:
    WIFI_SSID = "YOUR_WIFI_SSID"
    WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
    PRINTER_IP = "192.168.1.200"
    PRINTER_PORT = 9100
    IMAGE_URL = "http://example.com/sample.bmp"
