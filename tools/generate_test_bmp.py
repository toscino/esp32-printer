#!/usr/bin/env python3
"""
generate_test_bmp.py
Generates valid 1-bit monochrome Windows Bitmap (.bmp) files without external dependencies.
Ideal for testing ESP32 BMP downloaders and receipt printer raster algorithms.

Usage:
    python generate_test_bmp.py --width 384 --height 200 --output assets/samples/sample_test_58mm.bmp
    python generate_test_bmp.py --width 576 --height 300 --output assets/samples/sample_test_80mm.bmp
"""

import struct
import argparse
import os

def create_1bit_bmp(width: int, height: int, filepath: str):
    """
    Creates an uncompressed 1-bit monochrome BMP image with a test checkerboard/frame pattern.
    BMP rows are padded to 4-byte boundaries and stored bottom-up.
    """
    # 1 bit per pixel: width in bits converted to bytes
    row_bytes_unpadded = (width + 7) // 8
    # BMP rows must be multiple of 4 bytes
    row_bytes_padded = (row_bytes_unpadded + 3) & ~3
    
    image_size = row_bytes_padded * height
    offset = 54 + 8  # 14 (file header) + 40 (DIB header) + 8 (2-color palette)
    file_size = offset + image_size

    # --- BMP File Header (14 bytes) ---
    # Type ("BM"), Size, Reserved1, Reserved2, OffBits
    file_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, offset)

    # --- DIB Header / BITMAPINFOHEADER (40 bytes) ---
    # Size, Width, Height, Planes, BitCount, Compression, SizeImage, XPelsPerMeter, YPelsPerMeter, ClrUsed, ClrImportant
    dib_header = struct.pack(
        "<IIIHHIIIIII",
        40, width, height, 1, 1, 0, image_size, 2835, 2835, 2, 2
    )

    # --- Color Palette (2 entries of 4 bytes: B, G, R, 0) ---
    # Index 0 = Black (0x00, 0x00, 0x00, 0x00) -> 0 bit
    # Index 1 = White (0xFF, 0xFF, 0xFF, 0x00) -> 1 bit
    palette = struct.pack("<4B4B", 0, 0, 0, 0, 255, 255, 255, 0)

    # --- Generate Pixel Data (Bottom-Up) ---
    pixel_data = bytearray()

    for y in range(height):
        # Invert y for bottom-up representation
        actual_y = (height - 1) - y
        row_bits = []
        for x in range(width):
            # Draw a border frame and crosshatch pattern
            is_border = (actual_y < 4 or actual_y >= height - 4 or x < 4 or x >= width - 4)
            is_grid = (actual_y % 32 == 0) or (x % 32 == 0)
            is_diag = ((actual_y + x) % 16 == 0) and (x > 50 and x < width - 50) and (actual_y > 30 and actual_y < height - 30)

            # Black (0) or White (1)
            # Receipt printers print thermal black where bits are black / marked
            if is_border or is_grid or is_diag:
                row_bits.append(0)  # Black dot
            else:
                row_bits.append(1)  # White background

        # Pack bits into bytes (MSB first)
        row_bytes = bytearray()
        for b in range(0, len(row_bits), 8):
            byte_val = 0
            for bit_idx in range(8):
                if b + bit_idx < len(row_bits):
                    byte_val |= (row_bits[b + bit_idx] << (7 - bit_idx))
                else:
                    byte_val |= (1 << (7 - bit_idx))
            row_bytes.append(byte_val)

        # Add 4-byte row padding
        while len(row_bytes) < row_bytes_padded:
            row_bytes.append(0x00)

        pixel_data.extend(row_bytes)

    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(file_header)
        f.write(dib_header)
        f.write(palette)
        f.write(pixel_data)

    print(f"Generated 1-bit BMP ({width}x{height}, {file_size} bytes) -> {filepath}")

def main():
    parser = argparse.ArgumentParser(description="Generate monochrome 1-bit BMP test patterns")
    parser.add_argument("--width", type=int, default=384, help="Width in pixels (384 for 58mm, 576 for 80mm)")
    parser.add_argument("--height", type=int, default=240, help="Height in pixels")
    parser.add_argument("--output", default="assets/samples/sample_test_58mm.bmp", help="Output file path")
    args = parser.parse_args()

    create_1bit_bmp(args.width, args.height, args.output)

if __name__ == "__main__":
    main()
