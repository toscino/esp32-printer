"""
src/printer/raster.py
Streaming 1-bit Monochrome BMP to ESC/POS Raster graphics converter.
"""

from src.printer.escpos import make_raster_header, CMD_CUT_PARTIAL, CMD_FEED_5

class RasterStreamer:
    """
    Parses a 1-bit BMP stream and converts rows into ESC/POS GS v 0 raster commands.
    """
    @staticmethod
    def parse_bmp_header(header_54_bytes: bytes) -> tuple:
        """
        Parses standard Windows BMP 54-byte header.
        Returns: (width, height, bits_per_pixel, data_offset)
        """
        if header_54_bytes[:2] != b'BM':
            raise ValueError("Not a valid BMP file (missing 'BM' signature)")

        import struct
        data_offset = struct.unpack('<I', header_54_bytes[10:14])[0]
        width = struct.unpack('<i', header_54_bytes[18:22])[0]
        height = struct.unpack('<i', header_54_bytes[22:26])[0]
        bpp = struct.unpack('<H', header_54_bytes[28:30])[0]

        return (width, abs(height), bpp, data_offset)

    @staticmethod
    def invert_row_polarity(row_bytes: bytes) -> bytes:
        """
        Inverts 1-bit monochrome data where 0=White and 1=Black.
        Thermal printers burn on 1, skip on 0.
        """
        return bytes([~b & 0xFF for b in row_bytes])
