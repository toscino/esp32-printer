"""
src/data/wifi.py
Wi-Fi connection manager with status callbacks for visual feedback.
"""

import time
import network
import src.config as config

class WiFiManager:
    def __init__(self, ssid: str = None, password: str = None):
        self.ssid = ssid or config.WIFI_SSID
        self.password = password or config.WIFI_PASSWORD
        self.sta = network.WLAN(network.STA_IF)

    def is_connected(self) -> bool:
        return self.sta.isconnected()

    def get_ip(self) -> str:
        if self.sta.isconnected():
            return self.sta.ifconfig()[0]
        return "0.0.0.0"

    def connect(self, timeout_sec: int = 20, on_progress=None) -> bool:
        """
        Connects station interface to configured access point.
        on_progress callback is called with an incrementing integer step.
        """
        self.sta.active(True)
        if self.sta.isconnected():
            print(f"[WiFiManager] Already connected! IP: {self.sta.ifconfig()[0]}")
            return True

        print(f"[WiFiManager] Connecting to '{self.ssid}'...")
        self.sta.connect(self.ssid, self.password)
        start = time.time()
        step = 0

        while not self.sta.isconnected():
            step += 1
            if on_progress:
                on_progress(step)
            time.sleep(0.25)
            if time.time() - start > timeout_sec:
                print(f"[WiFiManager] Connection timeout after {timeout_sec}s")
                return False

        print(f"[WiFiManager] Connected successfully! IP: {self.sta.ifconfig()[0]}")
        return True
