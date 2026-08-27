#!/usr/bin/env python3
"""
tools/windows_print_test.py
Reusable PC-to-Printer test tool for raw TCP ESC/POS socket (port 9100).
"""

import socket
import argparse
import sys
import time
from datetime import datetime

DEFAULT_IP = "192.168.68.58"
DEFAULT_PORT = 9100

ESC = b"\x1b"
GS = b"\x1d"

CMD_INIT = ESC + b"@"
CMD_ALIGN_LEFT = ESC + b"a\x00"
CMD_ALIGN_CENTER = ESC + b"a\x01"
CMD_ALIGN_RIGHT = ESC + b"a\x02"

CMD_EMPHASIS_ON = ESC + b"E\x01"
CMD_EMPHASIS_OFF = ESC + b"E\x00"
CMD_DOUBLE_SIZE = ESC + b"!\x30"
CMD_NORMAL_SIZE = ESC + b"!\x00"
CMD_FEED_5 = ESC + b"d\x05"
CMD_CUT_PARTIAL = GS + b"V\x42\x00"

def test_connection(ip: str, port: int, timeout: float = 4.0) -> bool:
    print(f"[*] Checking TCP connection to {ip}:{port}...")
    start = time.time()
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((ip, port))
        elapsed_ms = (time.time() - start) * 1000
        sock.close()
        print(f"[+] Connected to printer in {elapsed_ms:.1f} ms!")
        return True
    except Exception as e:
        print(f"[-] Connection failed: {e}")
        return False

def send_bytes(ip: str, port: int, data: bytes) -> bool:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5.0)
        sock.connect((ip, port))
        sock.sendall(data)
        sock.close()
        return True
    except Exception as e:
        print(f"[-] Send error: {e}")
        return False

def make_qr_code(text: str, size: int = 6) -> bytes:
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

def print_receipt(ip: str, port: int):
    buf = bytearray()
    buf += CMD_INIT
    buf += CMD_ALIGN_CENTER + CMD_DOUBLE_SIZE + b"HOST PC TEST\n"
    buf += CMD_NORMAL_SIZE + CMD_EMPHASIS_ON + b"ESC/POS Socket Verification\n" + CMD_EMPHASIS_OFF
    buf += b"================================\n"
    buf += CMD_ALIGN_LEFT
    buf += f"Timestamp : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n".encode("utf-8")
    buf += f"Target    : {ip}:{port}\n".encode("utf-8")
    buf += b"Status    : Verified OK\n"
    buf += b"--------------------------------\n"
    buf += CMD_ALIGN_CENTER
    buf += b"Scan Repo:\n"
    buf += make_qr_code("https://github.com/toscino/esp32-printer", size=6)
    buf += b"\n" + CMD_FEED_5 + CMD_CUT_PARTIAL
    if send_bytes(ip, port, bytes(buf)):
        print("[+] Test receipt printed!")

def main():
    parser = argparse.ArgumentParser(description="Windows PC Network Printer Test Tool")
    parser.add_argument("--ip", default=DEFAULT_IP, help=f"Printer IP (default {DEFAULT_IP})")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Printer Port (default {DEFAULT_PORT})")
    parser.add_argument("--check", action="store_true", help="Check socket link only")
    parser.add_argument("--receipt", action="store_true", help="Print full test receipt")
    parser.add_argument("--text", type=str, help="Print plain text message")
    parser.add_argument("--qr", type=str, help="Print QR code")
    parser.add_argument("--cut", action="store_true", help="Feed & cut paper")
    args = parser.parse_args()

    if args.check:
        test_connection(args.ip, args.port)
    elif args.receipt or (not args.text and not args.qr and not args.cut):
        if test_connection(args.ip, args.port):
            print_receipt(args.ip, args.port)
    elif args.text:
        send_bytes(args.ip, args.port, CMD_INIT + args.text.encode("utf-8") + b"\n" + CMD_FEED_5 + CMD_CUT_PARTIAL)
    elif args.qr:
        send_bytes(args.ip, args.port, CMD_INIT + make_qr_code(args.qr) + b"\n" + CMD_FEED_5 + CMD_CUT_PARTIAL)
    elif args.cut:
        send_bytes(args.ip, args.port, CMD_INIT + CMD_FEED_5 + CMD_CUT_PARTIAL)

if __name__ == "__main__":
    main()
