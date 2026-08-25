# 🔌 Hardware & Pinout Reference (ESP32-S3-Matrix)

## 🧭 Hardware Overview

### 1. Waveshare ESP32-S3-Matrix Board
- **MCU**: ESP32-S3 (Xtensa Dual-Core 32-bit LX7 @ up to 240MHz, 2.4GHz Wi-Fi + BLE 5)
- **RGB LED Matrix**: 8x8 WS2812B NeoPixel Grid (64 LEDs)
  - **Data Pin**: `GPIO 14`
- **6-Axis IMU (Accelerometer + Gyroscope)**: QMI8658 / QMI8658C
  - **I2C Bus ID**: `0`
  - **SDA Pin**: `GPIO 11`
  - **SCL Pin**: `GPIO 12`
  - **I2C Address**: `0x6B` (or `0x6A` depending on SA0)
  - **Interrupt Pins**: `INT1 = GPIO 10`, `INT2 = GPIO 13`
- **USB**: Native USB Type-C CDC / JTAG

---

## 🖨️ Receipt Printer (Future Phase)
- **Interface**: 10/100 Ethernet RJ45
- **Protocol**: Raw TCP Socket / JetDirect (Port **9100**)
- **Paper Width**:
  - **58mm**: ~384 printable dots (~48 bytes/line)
  - **80mm**: ~576 printable dots (~72 bytes/line)
