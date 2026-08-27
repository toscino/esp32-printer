"""
src/core/app.py
Central application state machine for ESP32 Morning Dump Printer.
"""

import time
from src.boards import get_board
from src.data.wifi import WiFiManager
from src.data.morning_dump import MorningDumpClient
from src.printer.client import PrinterClient

class App:
    def __init__(self):
        self.board = get_board()
        self.wifi = WiFiManager()
        self.printer = PrinterClient()
        self.dump_client = MorningDumpClient()

    def setup(self):
        print("==========================================")
        print("   ESP32 Morning Dump Printer Firmware    ")
        print("==========================================")
        self.board.init_hardware()
        self.board.flash_board_id(count=3)

    def execute_print_job(self) -> bool:
        """Runs the complete print workflow: connect -> fetch -> stream -> cut."""
        # 1. Connect Wi-Fi
        connected = self.wifi.connect(
            timeout_sec=20,
            on_progress=lambda step: self.board.indicate_wifi_connecting(step)
        )
        if not connected:
            self.board.indicate_error("Wi-Fi connection failed")
            time.sleep(2.0)
            self.board.indicate_standby()
            return False

        self.board.indicate_wifi_connected()
        time.sleep_ms(300)

        # 2. Indicate Printing & Connect to Printer Socket
        self.board.indicate_printing()
        if not self.printer.connect():
            self.board.indicate_error("Printer socket connection failed")
            time.sleep(2.0)
            self.board.indicate_standby()
            return False

        # 3. Stream Payload
        payload = self.dump_client.build_fallback_digest()
        sent = self.printer.send(payload)
        self.printer.close()

        if sent:
            print("[App] Print job completed successfully!")
            self.board.indicate_success()
            time.sleep(2.0)
            self.board.indicate_standby()
            return True
        else:
            self.board.indicate_error("Failed to send data to printer")
            time.sleep(2.0)
            self.board.indicate_standby()
            return False

    def run_loop(self):
        """Main idle loop polling physical triggers."""
        print("\n[App] Entering standby. Waiting for triggers (Double-tap / Button / Touch)...")
        while True:
            if self.board.check_triggers():
                print("[App] Trigger activated! Initiating print cycle...")
                self.execute_print_job()
                print("\n[App] Ready for next trigger...")
            time.sleep_ms(50)
