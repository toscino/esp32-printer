# 🔌 Hardware Reference: Waveshare ESP32-S3-Touch-LCD-1.54

The **Waveshare ESP32-S3-Touch-LCD-1.54** is a compact development board integrating a 1.54-inch capacitive touch IPS display, 6-axis IMU, and battery management.

---

## 📌 Board Specifications

| Feature | Specification |
| :--- | :--- |
| **MCU** | ESP32-S3R8 (Dual-core LX7 @ 240 MHz, 8MB PSRAM, 16MB Flash) |
| **Wireless** | 2.4 GHz Wi-Fi + Bluetooth 5 (LE) |
| **Display** | 1.54-inch IPS LCD, 240×240 resolution, 65K colors (ST7789V driver) |
| **Touchscreen** | Capacitive Touch (CST816T / CST816D driver, I2C interface) |
| **Sensors** | QMI8658 6-Axis IMU (or RTC PCF8563) on I2C bus |
| **Storage** | MicroSD (TF) Card Slot (SPI interface) |
| **Power** | USB Type-C & Lithium Battery charging management |

---

## 📍 Pinout & Peripheral Map

### 1. ST7789 IPS LCD Display (SPI)

| Signal | ESP32-S3 GPIO | Description |
| :--- | :--- | :--- |
| **LCD_MOSI / SDA** | **GPIO 7** | SPI Data Out |
| **LCD_SCLK / SCL** | **GPIO 6** | SPI Clock |
| **LCD_CS** | **GPIO 5** | SPI Chip Select (Active LOW) |
| **LCD_DC** | **GPIO 4** | Data / Command Select |
| **LCD_RST** | **GPIO 8** | Hardware Reset |
| **LCD_BL (Backlight)** | **GPIO 9** | Backlight PWM control |

### 2. CST816T Capacitive Touch & I2C Peripherals

| Signal | ESP32-S3 GPIO | Description |
| :--- | :--- | :--- |
| **TP_SDA / I2C SDA** | **GPIO 11** | I2C Data line (Shared with QMI8658) |
| **TP_SCL / I2C SCL** | **GPIO 12** | I2C Clock line (Shared with QMI8658) |
| **TP_RST** | **GPIO 13** | Touchscreen Reset |
| **TP_INT** | **GPIO 14** | Touchscreen Interrupt |

---

## 🎯 Board-Specific Roles in this Project

1. **Rich UI & Preview**:
   - Displays time, weather summary, print queue status, and preview thumbnail of the Morning Dump.
2. **Touch Interactive Triggers**:
   - **Tap "Print Now" Button**: Sends immediate print command to receipt printer.
   - **Swipe Gestures**: Cycle between preview pages or settings (Wi-Fi, printer IP, brightness).
3. **Motion Triggers**:
   - IMU double-tap or shake detection.
