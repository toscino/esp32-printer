"""
src/boards/matrix_board.py
Board implementation for Waveshare ESP32-S3-Matrix (8x8 WS2812 + QMI8658 IMU + Button).
"""

import time
from machine import Pin, I2C
from src.boards.base_board import BaseBoard
from src.drivers.ws2812 import WS2812Matrix, COLOR_OFF, COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW, COLOR_CYAN
from src.drivers.qmi8658 import QMI8658
import src.config as config

class MatrixBoard(BaseBoard):
    def __init__(self):
        self.matrix = None
        self.imu = None
        self.boot_btn = None

    def init_hardware(self):
        # 1. Initialize 8x8 WS2812 Matrix
        try:
            self.matrix = WS2812Matrix(
                pin=config.MATRIX_PIN_LED,
                num_leds=config.MATRIX_NUM_LEDS,
                brightness=config.MATRIX_DEFAULT_BRIGHTNESS
            )
        except Exception as e:
            print(f"[MatrixBoard] WS2812 init error: {e}")

        # 2. Initialize QMI8658 IMU
        try:
            i2c = I2C(config.I2C_BUS_ID, scl=Pin(config.I2C_SCL_PIN), sda=Pin(config.I2C_SDA_PIN), freq=config.I2C_FREQ)
            self.imu = QMI8658(i2c, address=config.QMI8658_ADDR)
            print("[MatrixBoard] QMI8658 IMU ready.")
        except Exception as e:
            print(f"[MatrixBoard] IMU init error: {e}")

        # 3. Initialize BOOT Button (GPIO 0)
        self.boot_btn = Pin(0, Pin.IN, Pin.PULL_UP)

    def flash_board_id(self, count: int = 3):
        """Flashes the last digit of the unique MAC address on the matrix."""
        try:
            import machine, ubinascii
            chip_id = ubinascii.hexlify(machine.unique_id()).decode().upper()
            last_char = chip_id[-1]
            print(f"\n[MatrixBoard] 🆔 Board ID: {chip_id} -> Flashing last digit: '{last_char}' {count}x")
            if self.matrix:
                self.matrix.flash_char(last_char, color=COLOR_CYAN, count=count, on_ms=320, off_ms=160)
        except Exception as e:
            print(f"[MatrixBoard] flash_board_id error: {e}")

    def indicate_wifi_connecting(self, step: int):
        if self.matrix:
            self.matrix.fill(COLOR_YELLOW if step % 2 == 0 else COLOR_OFF)
            self.matrix.show()

    def indicate_wifi_connected(self):
        if self.matrix:
            self.matrix.fill(COLOR_CYAN)
            self.matrix.show()

    def indicate_printing(self):
        if self.matrix:
            self.matrix.fill(COLOR_BLUE)
            self.matrix.show()

    def indicate_success(self):
        if self.matrix:
            self.matrix.fill(COLOR_GREEN)
            self.matrix.show()

    def indicate_error(self, message: str = ""):
        if self.matrix:
            self.matrix.fill(COLOR_RED)
            self.matrix.show()

    def indicate_standby(self):
        if self.matrix:
            self.matrix.clear()

    def check_triggers(self) -> bool:
        # Check BOOT button (Active LOW)
        if self.boot_btn and self.boot_btn.value() == 0:
            time.sleep_ms(50)  # Debounce
            if self.boot_btn.value() == 0:
                print("[TRIGGER] BOOT button pressed!")
                while self.boot_btn.value() == 0:
                    time.sleep_ms(20)
                return True

        # Check IMU double-tap
        if self.imu and self.imu.detect_double_tap(threshold=0.95):
            print("[TRIGGER] Double-tap detected!")
            return True

        return False
