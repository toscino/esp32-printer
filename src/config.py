"""
src/config.py
Master configuration for ESP32 Morning Dump Network Printer.
"""

# =============================================================
# Target Board Selection
# Options: "matrix" (ESP32-S3-Matrix) | "touch_lcd" (ESP32-S3-Touch-LCD-1.54)
# =============================================================
ACTIVE_BOARD = "matrix"

# =============================================================
# Network Printer Configuration (ESC/POS Raw TCP Socket)
# =============================================================
DEFAULT_PRINTER_IP = "192.168.68.58"
DEFAULT_PRINTER_PORT = 9100
PRINTER_TIMEOUT_SEC = 5.0
PRINTER_PAPER_WIDTH_DOTS = 384  # 384 for 58mm printer, 576 for 80mm

# =============================================================
# Morning Dump Aggregator Endpoint
# =============================================================
DEFAULT_IMAGE_URL = "http://192.168.68.50:8080/morning_dump.bmp"
DEFAULT_JSON_URL = "http://192.168.68.50:8080/morning_dump.json"

# =============================================================
# Credentials Fallback (overridden by secrets.py)
# =============================================================
try:
    import secrets
    WIFI_SSID = getattr(secrets, "WIFI_SSID", "Bacon")
    WIFI_PASSWORD = getattr(secrets, "WIFI_PASSWORD", "1111111111")
    PRINTER_IP = getattr(secrets, "PRINTER_IP", DEFAULT_PRINTER_IP)
    PRINTER_PORT = getattr(secrets, "PRINTER_PORT", DEFAULT_PRINTER_PORT)
    IMAGE_URL = getattr(secrets, "IMAGE_URL", DEFAULT_IMAGE_URL)
    JSON_URL = getattr(secrets, "JSON_URL", DEFAULT_JSON_URL)
except ImportError:
    WIFI_SSID = "Bacon"
    WIFI_PASSWORD = "1111111111"
    PRINTER_IP = DEFAULT_PRINTER_IP
    PRINTER_PORT = DEFAULT_PRINTER_PORT
    IMAGE_URL = DEFAULT_IMAGE_URL
    JSON_URL = DEFAULT_JSON_URL

# =============================================================
# Board Pin Definitions
# =============================================================
# Waveshare ESP32-S3-Matrix
MATRIX_PIN_LED = 14
MATRIX_NUM_LEDS = 64
MATRIX_DEFAULT_BRIGHTNESS = 0.05

# Waveshare ESP32-S3-Touch-LCD-1.54
LCD_DC_PIN = 4
LCD_CS_PIN = 5
LCD_SCLK_PIN = 6
LCD_MOSI_PIN = 7
LCD_RST_PIN = 8
LCD_BL_PIN = 9

TOUCH_RST_PIN = 13
TOUCH_INT_PIN = 14

# Shared I2C (QMI8658 IMU & Touch)
I2C_BUS_ID = 0
I2C_SDA_PIN = 11
I2C_SCL_PIN = 12
I2C_FREQ = 400000
QMI8658_ADDR = 0x6B
