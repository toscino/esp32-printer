"""
src/printer/escpos.py
ESC/POS Protocol command generator for thermal receipt printers.
"""

ESC = b"\x1b"
GS = b"\x1d"

CMD_INIT = ESC + b"@"
CMD_ALIGN_LEFT = ESC + b"a\x00"
CMD_ALIGN_CENTER = ESC + b"a\x01"
CMD_ALIGN_RIGHT = ESC + b"a\x02"

CMD_BOLD_ON = ESC + b"E\x01"
CMD_BOLD_OFF = ESC + b"E\x00"
CMD_EMPHASIS_ON = CMD_BOLD_ON
CMD_EMPHASIS_OFF = CMD_BOLD_OFF
CMD_DOUBLE_SIZE = ESC + b"!\x30"
CMD_DOUBLE_HEIGHT = ESC + b"!\x10"
CMD_NORMAL_SIZE = ESC + b"!\x00"
CMD_UNDERLINE_ON = ESC + b"-\x01"
CMD_UNDERLINE_OFF = ESC + b"-\x00"

CMD_FEED_3 = ESC + b"d\x03"
CMD_FEED_5 = ESC + b"d\x05"
CMD_CUT_PARTIAL = GS + b"V\x42\x00"

def make_qr_code(text: str, size: int = 6) -> bytes:
    """Generates native ESC/POS QR Code (Model 2) commands."""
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

def make_raster_header(width_pixels: int, height_pixels: int) -> bytes:
    """
    Generates ESC/POS `GS v 0` raster header for 1-bit bitmap images.
    width_pixels must be a multiple of 8.
    """
    x_bytes = width_pixels // 8
    xL = x_bytes & 0xFF
    xH = (x_bytes >> 8) & 0xFF
    yL = height_pixels & 0xFF
    yH = (height_pixels >> 8) & 0xFF
    return GS + bytes([0x76, 0x30, 0x00, xL, xH, yL, yH])
