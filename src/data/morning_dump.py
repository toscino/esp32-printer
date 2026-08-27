"""
src/data/morning_dump.py
HTTP Client to fetch Morning Dump news briefings and stream to printer.
"""

import socket
import src.config as config
from src.printer.escpos import CMD_INIT, CMD_ALIGN_CENTER, CMD_DOUBLE_SIZE, CMD_NORMAL_SIZE, CMD_EMPHASIS_ON, CMD_EMPHASIS_OFF, CMD_ALIGN_LEFT, CMD_FEED_5, CMD_CUT_PARTIAL, make_qr_code

class MorningDumpClient:
    def __init__(self, endpoint_url: str = None):
        self.endpoint_url = endpoint_url or config.IMAGE_URL

    def build_fallback_digest(self) -> bytes:
        """
        Builds a clean fallback text digest if image download endpoint is unavailable.
        """
        buf = bytearray()
        buf += CMD_INIT
        buf += CMD_ALIGN_CENTER + CMD_DOUBLE_SIZE + b"THE MORNING DUMP\n"
        buf += CMD_NORMAL_SIZE + CMD_EMPHASIS_ON + b"Daily Network Briefing\n" + CMD_EMPHASIS_OFF
        buf += b"================================\n"
        buf += CMD_ALIGN_LEFT
        buf += b"- Top Headline: Local Network Online\n"
        buf += b"- Weather     : Clear Skies\n"
        buf += b"- System Check: ESP32 Link Active\n"
        try:
            import machine, ubinascii
            uid = ubinascii.hexlify(machine.unique_id()).decode().upper()
            buf += f"- Board Node  : #{uid[-4:]} ({uid})\n".encode("utf-8")
        except Exception:
            pass
        buf += b"--------------------------------\n"
        buf += CMD_ALIGN_CENTER
        buf += b"Source Dashboard:\n"
        buf += make_qr_code("https://github.com/toscino/esp32-printer", size=6)
        buf += b"\n"
        buf += CMD_FEED_5 + CMD_CUT_PARTIAL
        return bytes(buf)
