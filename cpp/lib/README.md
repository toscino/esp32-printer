# 📚 Project-Specific Libraries (`lib/`)

This directory is intended for reusable C++ libraries and driver classes that are compiled with your main firmware.

Recommended components to extract here as the project matures:
- `NetPrinter`: TCP socket abstraction for ESC/POS commands
- `BmpStreamParser`: Streaming 1-bit monochrome bitmap decoder
- `MatrixStatus`: Driver for the ESP32-S3 onboard 8x8 WS2812 status display
