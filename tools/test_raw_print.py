#!/usr/bin/env python3
"""
test_raw_print.py
Utility to test network receipt printers directly over raw TCP (port 9100)
from your PC without flashing the ESP32.

Usage:
    python test_raw_print.py --ip 192.168.1.200 --port 9100 --text "Hello World"
    python test_raw_print.py --ip 192.168.1.200 --qr "https://github.com/toscino/esp32-printer"
    python test_raw_print.py --ip 192.168.1.200 --test-receipt
"""

import socket
import argparse
import sys

def connect_printer(ip: str, port: int = 9100, timeout: float = 5.0) -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    sock.connect((ip, port))
    return sock

def send_test_receipt(sock: socket.socket):
    commands = bytearray()
    
    # ESC @ : Initialize
    commands += b"\x1b@"
    
    # ESC a 1 : Center
    commands += b"\x1ba\x01"
    # ESC ! 0x10 : Double Height
    commands += b"\x1b!\x10"
    commands += b"HOST PC DIRECT TEST\n"
    
    # Normal text
    commands += b"\x1b!\x00"
    commands += b"--------------------------------\n"
    # Left align
    commands += b"\x1ba\x00"
    commands += b"Testing Ethernet ESC/POS Socket\n"
    commands += b"Port: 9100 (Raw TCP)\n"
    commands += b"Status: Connection OK!\n"
    commands += b"--------------------------------\n"
    
    # Feed & Cut (GS V 66 3)
    commands += b"\x1b\x64\x03"  # Feed 3 lines
    commands += b"\x1dV\x42\x00"  # Cut
    
    sock.sendall(commands)

def send_qr_code(sock: socket.socket, text: str):
    commands = bytearray()
    commands += b"\x1b@"       # Init
    commands += b"\x1ba\x01"   # Center align
    
    # Model 2
    commands += b"\x1d(k\x04\x001A2\x00"
    # Size 6
    commands += b"\x1d(k\x03\x001C\x06"
    # Error correction M
    commands += b"\x1d(k\x03\x001E1"
    # Store QR
    data = text.encode("utf-8")
    length = len(data) + 3
    pL = length & 0xFF
    pH = (length >> 8) & 0xFF
    commands += bytes([0x1D, 0x28, 0x6B, pL, pH, 0x31, 0x50, 0x30]) + data
    # Print QR
    commands += b"\x1d(k\x03\x001Q0"
    
    commands += b"\n" + text.encode("utf-8") + b"\n\n"
    commands += b"\x1dV\x42\x00" # Cut
    
    sock.sendall(commands)

def main():
    parser = argparse.ArgumentParser(description="Test ESC/POS Network Receipt Printer")
    parser.add_argument("--ip", default="192.168.1.200", help="Printer IP address")
    parser.add_argument("--port", type=int, default=9100, help="Printer raw port (default 9100)")
    parser.add_argument("--text", help="Print a simple text message")
    parser.add_argument("--qr", help="Print a QR code with given content")
    parser.add_argument("--test-receipt", action="store_true", help="Print complete test receipt")

    args = parser.parse_args()

    print(f"Connecting to printer at {args.ip}:{args.port}...")
    try:
        sock = connect_printer(args.ip, args.port)
        print("Connected!")
        
        if args.test_receipt or (not args.text and not args.qr):
            send_test_receipt(sock)
            print("Sent test receipt.")
        elif args.qr:
            send_qr_code(sock, args.qr)
            print(f"Sent QR code: {args.qr}")
        elif args.text:
            payload = b"\x1b@" + args.text.encode("utf-8") + b"\n\n\x1dV\x42\x00"
            sock.sendall(payload)
            print(f"Sent text: {args.text}")

        sock.close()
        print("Done!")
    except Exception as e:
        print(f"Error communicating with printer: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
