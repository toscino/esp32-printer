# 🖨️ ESP32-S3-Matrix Controller (MicroPython & C++)

ESP32-S3-Matrix project featuring interactive 8x8 RGB LED matrix animations, QMI8658 6-axis accelerometer/gyroscope tilt interaction, and future network receipt printer control over raw TCP (port 9100 / ESC/POS).

---

## 📂 Project Structure

```text
esp32-printer/
├── main.py                     # Main MicroPython app (LED blink, rainbow, & tilt spirit level)
├── matrix.py                   # 8x8 WS2812 RGB LED Matrix driver (GPIO 14)
├── qmi8658.py                  # QMI8658 6-Axis IMU driver (I2C: SDA=11, SCL=12)
├── config.py                   # Hardware pin definitions & settings
├── secrets.example.py          # Credentials template (copy to secrets.py)
├── .gitignore                  # Git rules for MicroPython, PIO, and secrets
│
├── experiments/                # 🧪 JANK LAB: Non-production code & quick test snippets
│   ├── README.md               # Guidelines for scratchpad and snippets
│   ├── snippets/               # Standalone test scripts to run directly via mpremote
│   │   ├── micropython_blink_test.py    # Minimal 10-line NeoPixel blinker
│   │   ├── micropython_i2c_scan.py      # I2C device scanner
│   │   ├── micropython_color_tilt.py    # Direct Accel -> RGB color mapper
│   │   ├── raw_socket_test.cpp          # Draft C++ raw socket tester
│   │   └── escpos_helpers_draft.cpp     # Draft C++ ESC/POS helpers
│   └── scratchpad/
│       └── test_log.md         # Hardware notebook & test results
│
├── cpp/                        # 📦 C++ / PlatformIO codebase (preserved for testing)
│   ├── platformio.ini          # PlatformIO config for ESP32-S3
│   ├── src/main.cpp            # C++ Arduino firmware
│   ├── include/                # C++ headers (config.h, credentials.example.h)
│   └── lib/                    # C++ modules
│
├── tools/                      # Host PC Python utilities
│   ├── test_raw_print.py       # Print test receipts/QR directly from PC over port 9100
│   └── generate_test_bmp.py    # Generates 1-bit monochrome test BMP images
│
└── docs/                       # Technical references
    ├── hardware.md             # Pinouts (LED Matrix GPIO 14, I2C SDA 11 / SCL 12)
    └── escpos_protocol.md      # ESC/POS commands & bitmap raster cheatsheet
```

---

## ⚡ MicroPython Quickstart (using `mpremote`)

### 1. Install `mpremote` (if needed)
```bash
pip install mpremote
```

### 2. Run directly on ESP32 without flashing to filesystem
You can execute files on your connected ESP32-S3 instantly:
```bash
# Run the full interactive demo (LED blink + Accelerometer tilt bubble level)
mpremote run main.py

# Or run any isolated test snippet from the Jank Lab:
mpremote run experiments/snippets/micropython_blink_test.py
mpremote run experiments/snippets/micropython_i2c_scan.py
mpremote run experiments/snippets/micropython_color_tilt.py
```

### 3. Copy files to the ESP32 for standalone boot
```bash
mpremote cp config.py :config.py
mpremote cp matrix.py :matrix.py
mpremote cp qmi8658.py :qmi8658.py
mpremote cp main.py :main.py
```

### 4. Interactive REPL
```bash
mpremote repl
```

---

## 🎮 What `main.py` Does
1. **LED Check**: Flashes primary colors and runs a smooth rainbow gradient across all 64 LEDs on GPIO 14.
2. **I2C Bus Scan**: Detects the onboard QMI8658 IMU on GPIO 11 (SDA) / GPIO 12 (SCL) at address `0x6B`.
3. **Tilt Bubble / Spirit Level Demo**: Uses real-time accelerometer readings `(ax, ay)` to render a glowing 2x2 physics ball that rolls across the 8x8 matrix as you tilt the board in your hands. The ball color dynamically shifts from **Green** (flat) to **Yellow/Orange/Red** (steep tilt).
