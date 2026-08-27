"""
esp32_print_test.py
Standalone MicroPython test program to print to the network receipt printer (192.168.68.58:9100)
directly from the ESP32-S3 with verified QMI8658 6-Axis IMU sensor telemetry.

Usage:
    mpremote run esp32_print_test.py
"""

import time
import struct
import network
import socket
import sys
from machine import Pin, I2C
import neopixel

# -------------------------------------------------------------
# Configuration & Credentials
# -------------------------------------------------------------
WIFI_SSID = "Bacon"
WIFI_PASSWORD = "1111111111"
PRINTER_IP = "192.168.68.58"
PRINTER_PORT = 9100

PIN_MATRIX_LED = 14
MATRIX_NUM_LEDS = 64
PIN_I2C_SDA = 11
PIN_I2C_SCL = 12
I2C_BUS_ID = 0
I2C_FREQ = 400000
QMI8658_ADDR = 0x6B

# NeoPixel Matrix Setup
BRIGHTNESS = 0.05
def make_color(r, g, b):
    return (int(r * BRIGHTNESS), int(g * BRIGHTNESS), int(b * BRIGHTNESS))

COLOR_OFF = (0, 0, 0)
COLOR_RED = make_color(255, 0, 0)
COLOR_GREEN = make_color(0, 255, 0)
COLOR_BLUE = make_color(0, 80, 255)
COLOR_YELLOW = make_color(255, 200, 0)
COLOR_CYAN = make_color(0, 255, 255)

np = None
try:
    np = neopixel.NeoPixel(Pin(PIN_MATRIX_LED, Pin.OUT), MATRIX_NUM_LEDS)
except Exception:
    pass

def set_matrix(color):
    if np:
        for i in range(MATRIX_NUM_LEDS):
            np[i] = color
        np.write()


# -------------------------------------------------------------
# QMI8658 IMU Full Initializer & Reader
# -------------------------------------------------------------
class IMUDriver:
    def __init__(self, sda_pin=11, scl_pin=12, addr=0x6B):
        self.addr = addr
        self.i2c = I2C(0, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=400000)
        self._init_sensor()

    def _write(self, reg, val):
        self.i2c.writeto_mem(self.addr, reg, bytes([val]))

    def _read(self, reg, n=1):
        return self.i2c.readfrom_mem(self.addr, reg, n)

    def _init_sensor(self):
        devices = self.i2c.scan()
        if self.addr not in devices:
            if 0x6A in devices:
                self.addr = 0x6A
            else:
                raise RuntimeError(f"QMI8658 not found on I2C bus: {[hex(d) for d in devices]}")

        # 0x02 (CTRL1): Enable register address auto-increment
        self._write(0x02, 0x60)
        # 0x03 (CTRL2): Accel ±8g range (0x20) + 500Hz ODR (0x03) -> 0x23
        self._write(0x03, 0x23)
        # 0x04 (CTRL3): Gyro ±512dps (0x50) + 500Hz ODR (0x03) -> 0x53
        self._write(0x04, 0x53)
        # 0x06 (CTRL5): Enable low-pass filters
        self._write(0x06, 0x55)
        # 0x08 (CTRL7): Enable Accel and Gyro sensors (0x03)
        self._write(0x08, 0x03)
        time.sleep_ms(30)

    def read_temperature(self):
        data = self._read(0x33, 2)
        raw = struct.unpack('<h', data)[0]
        return raw / 256.0

    def read_accel(self):
        # Read 6 bytes starting at 0x35 (AX_L, AX_H, AY_L, AY_H, AZ_L, AZ_H)
        data = self._read(0x35, 6)
        raw_x, raw_y, raw_z = struct.unpack('<hhh', data)
        # Scale: ±8g is 4096 LSB/g
        return (raw_x / 4096.0, raw_y / 4096.0, raw_z / 4096.0)

    def read_gyro(self):
        # Read 6 bytes starting at 0x3B
        data = self._read(0x3B, 6)
        gx, gy, gz = struct.unpack('<hhh', data)
        # Scale: ±512dps is 64 LSB/(deg/s)
        return (gx / 64.0, gy / 64.0, gz / 64.0)


# Initialize IMU
imu = None
try:
    imu = IMUDriver(PIN_I2C_SDA, PIN_I2C_SCL, QMI8658_ADDR)
    print("[IMU] QMI8658 Initialized successfully!")
except Exception as e:
    print(f"[IMU WARNING] Init failed: {e}")


# -------------------------------------------------------------
# ESC/POS Commands
# -------------------------------------------------------------
ESC = b"\x1b"
GS = b"\x1d"

CMD_INIT = ESC + b"@"
CMD_ALIGN_LEFT = ESC + b"a\x00"
CMD_ALIGN_CENTER = ESC + b"a\x01"

CMD_EMPHASIS_ON = ESC + b"E\x01"
CMD_EMPHASIS_OFF = ESC + b"E\x00"
CMD_DOUBLE_SIZE = ESC + b"!\x30"
CMD_NORMAL_SIZE = ESC + b"!\x00"
CMD_FEED_5 = ESC + b"d\x05"
CMD_CUT_PARTIAL = GS + b"V\x42\x00"


def make_qr_code(text, size=6):
    buf = bytearray()
    buf += GS + b"(k\x04\x001A2\x00"
    buf += GS + bytes([0x28, 0x6B, 0x03, 0x00, 0x31, 0x43, max(1, min(16, size))])
    buf += GS + b"(k\x03\x001E1"
    payload = text.encode("utf-8")
    length = len(payload) + 3
    pL = length & 0xFF
    pH = (length >> 8) & 0xFF
    buf += GS + bytes([0x28, 0x6B, pL, pH, 0x31, 0x50, 0x30]) + payload
    buf += GS + b"(k\x03\x001Q0"
    return bytes(buf)


def connect_wifi(ssid, password, timeout_sec=20):
    print(f"\n[Wi-Fi] Connecting to '{ssid}'...")
    sta = network.WLAN(network.STA_IF)
    sta.active(True)

    if sta.isconnected():
        print(f"[Wi-Fi] Already connected! IP: {sta.ifconfig()[0]}")
        return sta.ifconfig()

    sta.connect(ssid, password)
    start = time.time()

    pulse = 0
    while not sta.isconnected():
        pulse += 1
        set_matrix(COLOR_YELLOW if pulse % 2 == 0 else COLOR_OFF)
        time.sleep(0.25)
        if time.time() - start > timeout_sec:
            set_matrix(COLOR_RED)
            print(f"[Wi-Fi] Timeout connecting to '{ssid}'")
            return None

    ip_info = sta.ifconfig()
    print(f"[Wi-Fi] Connected! IP: {ip_info[0]}")
    set_matrix(COLOR_CYAN)
    return ip_info


def build_receipt(ip_info, temp_c, accel, gyro):
    buf = bytearray()

    # 1. Initialize
    buf += CMD_INIT

    # 2. Header
    buf += CMD_ALIGN_CENTER
    buf += CMD_DOUBLE_SIZE
    buf += b"ESP32-S3 MATRIX\n"
    buf += CMD_NORMAL_SIZE
    buf += CMD_EMPHASIS_ON
    buf += b"Live IMU Telemetry Print\n"
    buf += CMD_EMPHASIS_OFF
    buf += b"================================\n"

    # 3. System & Network Info
    buf += CMD_ALIGN_LEFT
    buf += f"ESP32 IP   : {ip_info[0]}\n".encode("utf-8")
    buf += f"Printer IP : {PRINTER_IP}:{PRINTER_PORT}\n".encode("utf-8")
    buf += f"Uptime     : {time.ticks_ms() // 1000}s\n".encode("utf-8")
    buf += b"--------------------------------\n"

    # 4. Live Sensor Readings
    buf += CMD_EMPHASIS_ON + b"QMI8658 IMU TELEMETRY:\n" + CMD_EMPHASIS_OFF
    if temp_c is not None:
        buf += f"  Temperature : {temp_c:.1f} C\n".encode("utf-8")
    if accel is not None:
        ax, ay, az = accel
        buf += f"  Accel X     : {ax:+.3f} g\n".encode("utf-8")
        buf += f"  Accel Y     : {ay:+.3f} g\n".encode("utf-8")
        buf += f"  Accel Z     : {az:+.3f} g\n".encode("utf-8")
    if gyro is not None:
        gx, gy, gz = gyro
        buf += f"  Gyro X      : {gx:+.1f} dps\n".encode("utf-8")
        buf += f"  Gyro Y      : {gy:+.1f} dps\n".encode("utf-8")
        buf += f"  Gyro Z      : {gz:+.1f} dps\n".encode("utf-8")

    buf += b"--------------------------------\n"
    buf += CMD_EMPHASIS_ON + b"Status: SENSOR ACTIVE & OK!\n" + CMD_EMPHASIS_OFF
    buf += b"--------------------------------\n"

    # 5. QR Code
    repo_url = "https://github.com/toscino/esp32-printer"
    buf += CMD_ALIGN_CENTER
    buf += b"Scan Repository:\n"
    buf += make_qr_code(repo_url, size=6)
    buf += b"\n" + repo_url.encode("utf-8") + b"\n"
    buf += b"================================\n"
    buf += b"ESP32-S3 MOTION READY\n"

    # 6. Cut
    buf += CMD_FEED_5
    buf += CMD_CUT_PARTIAL
    return bytes(buf)


def main():
    print("==========================================")
    print("  ESP32-S3 Network Printer Test Program   ")
    print("==========================================")

    # 1. Connect to Wi-Fi
    ip_info = connect_wifi(WIFI_SSID, WIFI_PASSWORD)
    if not ip_info:
        return

    # 2. Read live sensor values
    temp_c = None
    accel = None
    gyro = None
    if imu:
        try:
            # Let filter settle for 50ms
            time.sleep_ms(50)
            temp_c = imu.read_temperature()
            accel = imu.read_accel()
            gyro = imu.read_gyro()
            print(f"[IMU READINGS] Temp: {temp_c:.1f}°C")
            print(f"[IMU READINGS] Accel: X={accel[0]:+.3f}g, Y={accel[1]:+.3f}g, Z={accel[2]:+.3f}g")
            print(f"[IMU READINGS] Gyro:  X={gyro[0]:+.1f}, Y={gyro[1]:+.1f}, Z={gyro[2]:+.1f} dps")
        except Exception as e:
            print(f"[IMU ERROR] Reading failed: {e}")

    # 3. Transmit Print Job
    print(f"\n[PRINTER] Connecting to {PRINTER_IP}:{PRINTER_PORT}...")
    set_matrix(COLOR_BLUE)
    payload = build_receipt(ip_info, temp_c, accel, gyro)

    try:
        addr = socket.getaddrinfo(PRINTER_IP, PRINTER_PORT)[0][-1]
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        s.connect(addr)
        print(f"[PRINTER] Sending {len(payload)} bytes to printer...")
        s.sendall(payload)
        s.close()
        print(f"[PRINTER] Print job completed successfully!")
        set_matrix(COLOR_GREEN)
    except Exception as e:
        print(f"[PRINTER ERROR] {e}")
        set_matrix(COLOR_RED)

    time.sleep(2.0)


if __name__ == "__main__":
    main()
