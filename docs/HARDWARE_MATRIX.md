# 🔌 Hardware Reference: Waveshare ESP32-S3-Matrix

The **Waveshare ESP32-S3-Matrix** is an ultra-compact development board featuring an onboard 8x8 WS2812B RGB LED Matrix and a 6-axis IMU.

---

## 📌 Board Specifications

| Feature | Specification |
| :--- | :--- |
| **MCU** | ESP32-S3 (Xtensa® 32-bit LX7 Dual-Core up to 240 MHz) |
| **Wireless** | 2.4 GHz Wi-Fi (802.11 b/g/n) + Bluetooth® 5 (LE) |
| **Storage** | 4MB / 8MB Flash (PSRAM optional) |
| **USB** | Native USB Type-C (CDC Serial / JTAG) |
| **Display** | 8x8 Grid (64 LEDs) WS2812B Addressable RGB LEDs |
| **Sensors** | QMI8658 / QMI8658C 6-Axis IMU (Accelerometer + Gyroscope) |
| **User Input** | BOOT button (GPIO 0) |

---

## 📍 Pinout & Peripheral Map

| Peripheral | Signal | ESP32-S3 GPIO | Notes |
| :--- | :--- | :--- | :--- |
| **WS2812 RGB Matrix** | `DATA` | **GPIO 14** | Single-wire NeoPixel control |
| **QMI8658 IMU** | `I2C SDA` | **GPIO 11** | Bus ID: `0`, 400 kHz Fast-mode |
| **QMI8658 IMU** | `I2C SCL` | **GPIO 12** | I2C Addr: `0x6B` (or `0x6A`) |
| **QMI8658 IMU** | `INT1` | **GPIO 10** | Hardware interrupt 1 |
| **QMI8658 IMU** | `INT2` | **GPIO 13** | Hardware interrupt 2 |
| **User Button** | `BOOT` | **GPIO 0** | Active LOW, internal pull-up |

---

## ⚠️ Critical Hardware Calibration & Quirks

### 1. WS2812 RGB Color Channel Order (GRB)
The physical WS2812B NeoPixel LEDs on the Waveshare Matrix board accept bytes in **GRB (Green, Red, Blue)** sequence rather than standard RGB.

> **CRITICAL**: In driver code, you must remap input `(R, G, B)` tuples to `(G, R, B)` before writing to `neopixel.NeoPixel`.
> 
> ```python
> def _scale(self, color):
>     r, g, b = color
>     # Physical hardware order is Green, Red, Blue:
>     return (
>         int(g * self.brightness),  # Byte 1: Green
>         int(r * self.brightness),  # Byte 2: Red
>         int(b * self.brightness)   # Byte 3: Blue
>     )
> ```
> 
> *Without this swap, requesting `GREEN (0, 255, 0)` will light up RED on the board!*

---

### 2. Matrix Spatial Coordinates & Orientation
The board's canonical orientation is with the **USB-C port pointing UP (North / 12 o'clock)**:

```text
                  [ USB-C PORT (TOP / NORTH) ]
             (0,0)  (1,0)  (2,0)  (3,0)  (4,0)  (5,0)  (6,0)  (7,0)  ◄ Top Row
             (0,1)                                            (7,1)
  [LEFT]     (0,2)                                            (7,2)     [RIGHT]
  [WEST]     (0,3)             (3,3)  (4,3)                   (7,3)     [EAST]
             (0,4)             (3,4)  (4,4)                   (7,4)
             (0,5)               [Center 4 LEDs]              (7,5)
             (0,6)                                            (7,6)
             (0,7)  (1,7)  (2,7)  (3,7)  (4,7)  (5,7)  (6,7)  (7,7)  ◄ Bottom Row
                               [ BOTTOM / SOUTH ]
```

- **Top-Left**: `(0, 0)`
- **Top-Right**: `(7, 0)`
- **Bottom-Left**: `(0, 7)`
- **Bottom-Right**: `(7, 7)`
- **Center**: `(3,3), (4,3), (3,4), (4,4)`

---

### 3. QMI8658 Accelerometer & Tilt Axis Alignment
The QMI8658 IMU chip is physically rotated 90° on the PCB relative to the USB-C top orientation. To calibrate visual screen coordinates to physical board tilt:

- **Swap X & Y**: Raw Y-axis corresponds to Screen X; Raw X-axis corresponds to Screen Y.
- **Invert Polarities**: `Screen_X = -Raw_Y`, `Screen_Y = -Raw_X`.

#### Calibrated Tilt Table (USB-C Pointing UP):

| Physical Motion / Tilt | Visual LED Action | IMU Raw Readings | Target Grid Coord |
| :--- | :--- | :--- | :--- |
| **Flat / Level** on table | Center 4 LEDs light **WHITE** | $A_X \approx 0, A_Y \approx 0, A_Z \approx -1.0g$ | $(3.5, 3.5)$ |
| **Tilt UP / Forward** (raise USB-C edge) | Top row lights **GREEN** | $A_X > +0.25g$ (pitch forward) | $Y < 2.5$ |
| **Tilt DOWN / Backward** (raise bottom edge) | Bottom row lights **BLUE** | $A_X < -0.25g$ (pitch back) | $Y > 4.5$ |
| **Tilt LEFT** (raise left edge) | Left column lights **YELLOW** | $A_Y < -0.25g$ (bank left) | $X < 2.5$ |
| **Tilt RIGHT** (raise right edge) | Right column lights **RED** | $A_Y > +0.25g$ (bank right) | $X > 4.5$ |

#### Interactive Direction Test Tool:
Run the standalone calibration snippet anytime to verify:
```powershell
mpremote mount . run experiments/snippets/axis_direction_test.py
```

---

## 🎯 Board-Specific Roles in this Project

1. **Visual Feedback**:
   - **Yellow Pulse**: Wi-Fi connecting
   - **Cyan Solid**: Wi-Fi connected, fetching Morning Dump
   - **Blue Solid**: Streaming print payload over TCP 9100
   - **Green Flash**: Print successfully completed (2 seconds, then dark standby)
   - **Red Alert**: Network or socket error
2. **Motion Triggers**:
   - **Double-Tap**: Physical double tap on board triggers immediate morning print job.
   - **Spirit Level**: Tilt physics animation when in standby mode.
3. **Button Trigger**:
   - Short press on **GPIO 0 (BOOT)**: Manual print trigger.
