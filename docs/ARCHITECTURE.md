# 🏛️ Architecture & System Design

This document details the software architecture, data flow, and module boundaries for the **ESP32 Daily Morning Dump Network Printer** project.

---

## 🎯 Project Mission

The goal is to have a dedicated microcontroller device—either a **Waveshare ESP32-S3-Matrix** or **Waveshare ESP32-S3-Touch-LCD-1.54**—that connects to the local network over Wi-Fi, fetches a daily morning briefing / news aggregation summary (the **"Morning Dump"**, formatted as a 1-bit monochrome raster BMP or formatted text/JSON), and transmits it over raw TCP port **9100** to an ESC/POS network receipt printer (currently configured at `192.168.68.58:9100`) upon user request.

---

## 🔄 End-to-End Data Flow

```mermaid
graph TD
    A[Trigger Event<br/>Double-Tap / Touch / BOOT / Schedule] --> B[Core State Machine<br/>src/core/app.py]
    B --> C[Wi-Fi Manager<br/>src/data/wifi.py]
    C -->|Connected| D[Morning Dump Client<br/>src/data/morning_dump.py]
    D -->|HTTP GET BMP / JSON| E[News Aggregator Server]
    E -->|Stream 1-bit BMP| D
    D --> F[ESC/POS Raster Engine<br/>src/printer/raster.py]
    F --> G[Raw TCP Client<br/>src/printer/client.py]
    G -->|Port 9100 Stream| H[Network Thermal Receipt Printer<br/>192.168.68.58:9100]
    H --> I[Physical Paper Receipt Cut]
    
    B --> J[Board UI Feedback<br/>8x8 LED Matrix / 1.54 Touch LCD]
```

---

## 📂 Source Code Structure (`src/`)

To keep hardware quirks, communication protocols, and business logic cleanly separated, all code lives in `src/` following this structure:

```text
src/
├── main.py               # Main boot script & lifecycle orchestrator
├── config.py             # Board selector, default endpoints, timeout settings
│
├── boards/               # 🔌 Hardware Abstraction Layer (HAL)
│   ├── __init__.py       # Auto-detects or loads active board profile
│   ├── base_board.py     # Base abstract class for common board interfaces
│   ├── matrix_board.py   # Waveshare ESP32-S3-Matrix (8x8 WS2812 + IMU + Button)
│   └── touch_lcd_board.py# Waveshare ESP32-S3-Touch-LCD-1.54 (ST7789 + Touch + IMU)
│
├── drivers/              # 🧩 Low-Level Component Drivers
│   ├── qmi8658.py        # QMI8658 6-Axis IMU (Accel, Gyro, Tap, Double-Tap)
│   ├── ws2812.py         # WS2812 8x8 NeoPixel Matrix animations & status colors
│   ├── st7789.py         # ST7789 SPI LCD Display driver
│   └── cst816t.py        # CST816T I2C Capacitive Touch driver
│
├── printer/              # 🖨️ ESC/POS Printing Engine
│   ├── client.py         # Raw TCP Socket client (port 9100 with timeout & retry)
│   ├── escpos.py         # Command generator (Text formatting, Align, Barcodes, QR, Cut)
│   └── raster.py         # 1-bit Monochrome BMP parser & streaming ESC/POS `GS v 0` rasterizer
│
├── data/                 # 🌐 Network & Content Management
│   ├── wifi.py           # Robust Wi-Fi connection manager with state callbacks
│   └── morning_dump.py   # HTTP client to fetch morning dump BMPs or JSON summaries
│
└── core/                 # ⚙️ Application Logic & Event Orchestration
    ├── app.py            # Central State Machine (IDLE -> FETCHING -> PRINTING -> SLEEP)
    └── triggers.py       # Trigger handlers (Double-Tap, Touch gestures, BOOT button)
```

---

## 🎛️ State Machine Lifecycle

```mermaid
stateDiagram-v2
    [*] --> BOOT : Power on / Reset
    BOOT --> INIT_HARDWARE : Read config & initialize HAL
    INIT_HARDWARE --> IDLE : Board ready (LED/LCD shows standby)
    
    IDLE --> CONNECTING_WIFI : Trigger event (Tap / Touch / Schedule)
    CONNECTING_WIFI --> FETCHING_DATA : Wi-Fi established
    CONNECTING_WIFI --> ERROR : Timeout / Auth failure
    
    FETCHING_DATA --> STREAMING_PRINT : Downloaded BMP / Payload
    FETCHING_DATA --> ERROR : HTTP / Server error
    
    STREAMING_PRINT --> PRINT_COMPLETE : 9100 TCP buffer flushed & cut
    STREAMING_PRINT --> ERROR : Socket connection refused / timeout
    
    PRINT_COMPLETE --> IDLE : Return to standby (Matrix Green -> Off)
    ERROR --> IDLE : Alert on Matrix/LCD (Red) -> Reset to standby
```

---

## 🛡️ Key Principles for Development & AI Assistants

1. **Zero Unnecessary Dependencies**: Firmware runs purely on standard MicroPython library modules (`socket`, `struct`, `network`, `time`, `machine`, `neopixel`).
2. **Streamed Printing (Memory Safety)**: ESP32 memory is constrained. Large receipt images (e.g. 384x1200 px) are read from HTTP in chunks and streamed directly to the printer socket without buffering the entire image into RAM.
3. **Hardware Swappability**: Switching between the **Matrix** board and the **Touch-LCD** board is a single line in `config.py` (`ACTIVE_BOARD = "matrix"` or `"touch_lcd"`).
4. **Environment Isolation**: Private credentials (`WIFI_SSID`, `WIFI_PASSWORD`, `PRINTER_IP`, `API_URL`) live exclusively in `secrets.py` (which is in `.gitignore`).
5. **Matrix Hardware Quirks**: 
   - **WS2812 GRB Byte Order**: Physical LEDs expect Green first `(G, R, B)`. Always map RGB through `_scale()`.
   - **IMU Orientation**: With USB-C pointing UP, IMU axes must be swapped ($X \leftrightarrow Y$) and inverted ($Screen_X = -Raw_Y, Screen_Y = -Raw_X$). See [docs/HARDWARE_MATRIX.md](file:///c:/Users/ianmb/.gemini/antigravity-ide/scratch/esp32-printer/docs/HARDWARE_MATRIX.md) for the full calibration table.
