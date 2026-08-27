"""
src/printer/client.py
TCP Socket Client for communicating directly with ESC/POS network printers (Port 9100).
"""

import socket
import src.config as config

class PrinterClient:
    def __init__(self, ip: str = None, port: int = None, timeout: float = None):
        self.ip = ip or config.PRINTER_IP
        self.port = port or config.PRINTER_PORT
        self.timeout = timeout or config.PRINTER_TIMEOUT_SEC
        self.sock = None

    def connect(self) -> bool:
        """Opens raw TCP socket to the printer."""
        try:
            addr = socket.getaddrinfo(self.ip, self.port)[0][-1]
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.timeout)
            self.sock.connect(addr)
            return True
        except Exception as e:
            print(f"[PrinterClient] Connection error to {self.ip}:{self.port} -> {e}")
            self.sock = None
            return False

    def send(self, data: bytes) -> bool:
        """Transmits raw byte stream to printer."""
        if not self.sock:
            if not self.connect():
                return False
        try:
            self.sock.sendall(data)
            return True
        except Exception as e:
            print(f"[PrinterClient] Send error: {e}")
            return False

    def close(self):
        """Closes TCP socket cleanly."""
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
