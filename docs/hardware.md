# 🔌 Hardware & Network Architecture

## 🧭 Hardware Overview

### 1. Microcontroller: ESP32-S3-Matrix
- **SoC**: ESP32-S3 (Dual-core Xtensa LX7 @ up to 240MHz, 2.4GHz Wi-Fi + BLE 5)
- **Onboard Matrix**: 8x8 WS2812 RGB LED Matrix
- **RGB Data Pin**: GPIO 8 (or GPIO 14 depending on PCB revision)
- **USB**: Native USB CDC Serial / JTAG

### 2. Receipt Printer: Ethernet ESC/POS
- **Interface**: 10/100 Ethernet RJ45
- **Protocol**: Raw TCP socket / JetDirect (Port **9100**)
- **Paper Width Options**:
  - **58mm**: ~384 printable dots across (~48 bytes per line)
  - **80mm**: ~576 printable dots across (~72 bytes per line)

---

## 🌐 Network Topology

```
                  [ Cloud / Web Server ]
                            │
               HTTP GET (Hosted .bmp image)
                            │
                            ▼
      ┌───────────────────────────────────────────┐
      │           ESP32-S3-Matrix                 │
      │  - Fetches & parses 1-bit BMP stream      │
      │  - Translates into ESC/POS 'GS v 0'       │
      │  - Visual feedback on 8x8 RGB LED Matrix  │
      └─────────────────────┬─────────────────────┘
                            │
              Raw TCP Socket (Port 9100)
                            │
                            ▼
              ┌───────────────────────────┐
              │  Ethernet Receipt Printer │
              │  (ESC/POS Thermal Engine) │
              └───────────────────────────┘
```

---

## 💡 Status Matrix LED Color Coding (Idea)

| Status | 8x8 LED Display | Meaning |
|---|---|---|
| 🟡 **Yellow Pulsing** | Connecting to Wi-Fi | Connecting to local AP |
| 🔵 **Blue Constant** | Wi-Fi Ready | Idle / Waiting for print jobs |
| 🟢 **Green Animated** | Printing / Streaming | Fetching BMP and pushing to printer |
| 🔴 **Red Solid** | Error | Printer offline, bad IP, or HTTP failure |
