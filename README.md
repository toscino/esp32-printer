# 🖨️ ESP32 Morning Dump Network Receipt Printer

An ESP32-S3 IoT companion device that connects to local Wi-Fi, fetches a daily morning briefing / news aggregation digest (the **"Morning Dump"** in 1-bit monochrome BMP or JSON/text), and prints it on demand to a local network thermal receipt printer over raw TCP (port **9100** / ESC/POS).

---

## 🎯 Project Overview & Purpose

### 1. The Core Idea
- **What it does**: On a physical trigger (e.g. physical double-tap, button press, touchscreen tap, or morning schedule), the ESP32 wakes up, connects to Wi-Fi, requests the daily morning briefing from a custom news aggregator endpoint, streams the raster graphics/text directly to the network receipt printer, cuts the paper, and provides visual status feedback on the display.
- **Supported Boards**:
  1. **Waveshare ESP32-S3-Matrix** (8x8 WS2812 RGB LED Matrix + QMI8658 6-axis IMU)
  2. **Waveshare ESP32-S3-Touch-LCD-1.54** (1.54" 240x240 IPS LCD + CST816T Capacitive Touch + IMU)
- **Target Printer**: Local ESC/POS Thermal Receipt Printer (Default: `192.168.68.58:9100` raw TCP).

---

## 📂 Repository Architecture & Folder Organization

This repository is strictly organized to separate **production firmware**, **reusable host tools**, **automated tests**, **scratchpad experiments**, and **documentation**:

```text
esp32-printer/
├── README.md                      # 📖 Primary project overview & quickstart (this file)
├── secrets.example.py             # 🔑 Credentials template (copy to secrets.py)
├── secrets.py                     # 🔒 Private Wi-Fi & Printer credentials (git-ignored)
│
├── docs/                          # 📚 Comprehensive Architecture & Hardware Specs
│   ├── ARCHITECTURE.md            # System design, data flow, state machine & module boundaries
│   ├── HARDWARE_MATRIX.md         # Specs & pinouts for Waveshare ESP32-S3-Matrix
│   ├── HARDWARE_TOUCH_LCD.md      # Specs & pinouts for Waveshare ESP32-S3-Touch-LCD-1.54
│   ├── MORNING_DUMP_SPEC.md       # Morning Dump news aggregator API contract & BMP spec
│   └── escpos_protocol.md         # ESC/POS commands & raster bitmap cheatsheet
│
├── src/                           # 🚀 Production ESP32 MicroPython Firmware
│   ├── main.py                    # Application entrypoint & boot orchestrator
│   ├── config.py                  # Global settings, board selector, timeouts, endpoints
│   │
│   ├── boards/                    # 🔌 Hardware Abstraction Layer (HAL)
│   │   ├── __init__.py            # Board factory (loads active board from config)
│   │   ├── base_board.py          # Abstract board interface
│   │   ├── matrix_board.py        # ESP32-S3-Matrix implementation
│   │   └── touch_lcd_board.py     # ESP32-S3-Touch-LCD-1.54 implementation
│   │
│   ├── drivers/                   # 🧩 Modular Hardware Drivers
│   │   ├── qmi8658.py             # QMI8658 6-Axis IMU (Accel, Gyro, Double-Tap, Temp)
│   │   ├── ws2812.py              # WS2812 8x8 NeoPixel Matrix controller & color presets
│   │   ├── st7789.py              # ST7789 SPI 240x240 LCD driver
│   │   └── cst816t.py             # CST816T I2C Capacitive Touch driver
│   │
│   ├── printer/                   # 🖨️ ESC/POS Thermal Receipt Engine
│   │   ├── client.py              # Raw TCP Socket client (port 9100 with retry/timeout)
│   │   ├── escpos.py              # Command generator (Text formatting, Align, QR, Cut)
│   │   └── raster.py              # 1-bit monochrome BMP streaming parser
│   │
│   ├── data/                      # 🌐 Network & Content Management
│   │   ├── wifi.py                # Robust Wi-Fi manager with progress callbacks
│   │   └── morning_dump.py        # Morning Dump fetcher & fallback digest builder
│   │
│   └── core/                      # ⚙️ Application Logic & Triggers
│       ├── app.py                 # Central State Machine (IDLE -> FETCH -> PRINT -> SLEEP)
│       └── triggers.py            # Physical trigger polling (Double-tap, Touch, Button)
│
├── tools/                         # 🛠️ Reusable Host PC Utilities (Runs on Windows/Mac/Linux)
│   ├── README.md                  # Guide for host desktop tools
│   ├── windows_print_test.py      # Direct PC-to-Network-Printer tester (CLI / Menu)
│   ├── simulate_morning_dump.py   # Mock local HTTP server simulating the morning dump backend
│   └── generate_test_bmp.py       # Generates sample 1-bit monochrome BMP files (384/576px)
│
├── test/                          # 🧪 Validation & Diagnostic Test Suites
│   ├── README.md                  # Test directory guide & how to run
│   ├── test_esp32_diagnostics.py  # Hardware self-test suite to run via mpremote
│   └── test_printer_network.py    # Desktop network printer validation script
│
├── experiments/                   # 🧪 Jank Lab: Scratchpad, POC snippets & lab notes
│   ├── README.md                  # Lab rules & snippet catalog
│   ├── snippets/                  # Isolated micro-scripts (run with `mpremote run`)
│   │   ├── micropython_blink_test.py
│   │   ├── micropython_i2c_scan.py
│   │   ├── micropython_color_tilt.py
│   │   └── tap_text_scroll.py
│   └── scratchpad/
│       └── test_log.md            # Hardware tinkering notes & logs
│
└── cpp/                           # 📦 Preserved PlatformIO C++ Codebase (Alternative firmware)
```

---

## ⚡ Quickstart & Common Commands

### 1. Test Printing Directly from Windows PC
You can test your network printer immediately from your PC without flashing the ESP32:
```powershell
# Interactive test menu
python tools/windows_print_test.py

# Or send a formatted test receipt directly:
python tools/windows_print_test.py --receipt
```

### 2. Run Hardware Self-Diagnostics on ESP32
Test onboard LEDs, I2C bus, and QMI8658 IMU sensor:
```powershell
mpremote run test/test_esp32_diagnostics.py
```

### 3. Run Production Firmware on ESP32 (Without Flashing)
Test the entire production firmware stack live on the connected ESP32:
```powershell
mpremote run src/main.py
```

### 4. Flash Firmware to Run on Boot
To make the ESP32 run the production firmware automatically every time it is powered on:
```powershell
# Copy src files to ESP32 root filesystem
mpremote cp src/main.py :main.py
mpremote cp -r src :src

# Reset board to test autorun
mpremote reset

# Monitor live serial output
mpremote repl
```

---

## 🔌 Hardware Pinouts Reference

| Board | Component | Pins / Interface |
| :--- | :--- | :--- |
| **ESP32-S3-Matrix** | 8x8 WS2812 Matrix | `GPIO 14` |
| **ESP32-S3-Matrix** | QMI8658 IMU | `SDA=GPIO 11`, `SCL=GPIO 12`, `Addr=0x6B` |
| **ESP32-S3-Matrix** | BOOT Button | `GPIO 0` (Active LOW) |
| **ESP32-S3-Touch-LCD-1.54** | ST7789 240x240 LCD | `MOSI=7, SCLK=6, CS=5, DC=4, RST=8, BL=9` |
| **ESP32-S3-Touch-LCD-1.54** | CST816T Touch | `SDA=11, SCL=12, RST=13, INT=14` |
| **Network Printer** | Thermal Receipt Printer | Port `9100` (Raw TCP, default: `192.168.68.58`) |
