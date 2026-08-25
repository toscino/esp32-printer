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
DEFAULT_BRIGHTNESS = 0.15  # 0.0 to 1.0 (keep low to save current & protect eyes!)

# True if matrix rows alternate direction (serpentine/zigzag wiring)
# Waveshare ESP32-S3-Matrix is typically progressive (linear left-to-right per row), 
# but toggle if coordinates look reversed on odd rows.
MATRIX_SERPENTINE = False

# ==========================================
# QMI8658 6-Axis IMU (Accelerometer + Gyro)
# ==========================================
PIN_I2C_SDA = 11
PIN_I2C_SCL = 12
I2C_BUS_ID = 0
I2C_FREQ = 400000          # 400 kHz Fast-mode I2C
QMI8658_DEFAULT_ADDR = 0x6B # Primary I2C address (0x6A if SA0 low)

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
