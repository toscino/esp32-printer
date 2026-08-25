# 🖨️ ESP32-S3 Network Receipt Printer Controller

ESP32-S3 (ESP32-S3-Matrix) firmware that fetches monochrome bitmap (.bmp) images from the web and prints them directly to an Ethernet thermal receipt printer over raw TCP (port 9100 / ESC/POS).

---

## 📂 Project Structure

```text
esp32-printer/
├── platformio.ini              # PlatformIO build environments (ESP32-S3 & standard ESP32)
├── .gitignore                  # Git ignore rules for PIO, secrets, binaries & OS files
├── README.md                   # Project overview and instructions
│
├── include/                    # Header files
│   ├── config.h                # Pin definitions, printer dot widths & timing
│   └── credentials.example.h   # Wi-Fi, printer IP, and URL template (copy to credentials.h)
│
├── src/                        # Production firmware source
│   └── main.cpp                # Main app: Wi-Fi, socket connection, test printing
│
├── lib/                        # Reusable C++ modules / libraries
├── test/                       # Unit and integration tests
├── docs/                       # Hardware pinouts & ESC/POS command cheatsheet
│   ├── escpos_protocol.md      # Command cheatsheet (GS v 0, alignment, QR codes)
│   └── hardware.md             # ESP32-S3 Matrix pinout & network topology
│
├── experiments/                # 🧪 JANK LAB: Non-production code & scratchpad
│   ├── README.md               # Guidelines on what goes in here
│   ├── snippets/               # Isolated code snippets, draft algorithms, test functions
│   ├── scratchpad/             # Test logs, hardware quirks, and session notes
│   └── test_payloads/          # Hex strings, raw ESC/POS dumps, weird BMPs
│
├── tools/                      # Host PC Python tools
│   ├── test_raw_print.py       # Print test text / QR / receipts directly from PC over port 9100
│   └── generate_test_bmp.py    # Generate valid 1-bit monochrome test BMP images
│
└── assets/                     # Sample assets & test files
    └── samples/
        └── sample_test_58mm.bmp
```

---

## 🚀 Quick Start

### 1. Configure Credentials
Copy `include/credentials.example.h` to `include/credentials.h` and update with your local network settings:
```c
#define WIFI_SSID       "YourWiFiNetwork"
#define WIFI_PASSWORD   "YourWiFiPassword"
#define PRINTER_IP      "192.168.1.200"
#define PRINTER_PORT    9100
#define IMAGE_URL       "http://your-server.com/test.bmp"
```
*(Note: `include/credentials.h` is git-ignored to prevent accidental credential leakage).*

### 2. Test Printer Directly from PC (Optional)
Before flashing the ESP32, verify your thermal printer's IP and port 9100 raw socket connection using the included Python tool:
```bash
# Print a test receipt
python tools/test_raw_print.py --ip 192.168.1.200 --test-receipt

# Print a QR code
python tools/test_raw_print.py --ip 192.168.1.200 --qr "https://github.com/toscino/esp32-printer"
```

### 3. Build and Flash ESP32
Using [PlatformIO](https://platformio.org/):
```bash
# Build
pio run -e esp32-s3-matrix

# Upload & Monitor Serial Output
pio run -e esp32-s3-matrix --target upload --target monitor
```

---

## 🧪 Experiments & Non-Production Code
All exploratory testing, rough code snippets, raw socket tests, and hardware notes belong in [`experiments/`](file:///c:/Users/ianmb/.gemini/antigravity-ide/scratch/esp32-printer/experiments/README.md).

---

## 🔗 Remote Repository
To link this local workspace to your GitHub repository:
```bash
git remote add origin https://github.com/toscino/esp32-printer.git
git branch -M main
git push -u origin main
```
