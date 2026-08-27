# 🧪 Test & Diagnostic Suites (`test/`)

This directory contains automated validation tests, hardware diagnostics, and unit tests.

---

## 🔬 Test Suites

### 1. `test_esp32_diagnostics.py`
Run on the connected ESP32-S3 board to verify onboard peripherals (LED matrix, I2C bus, QMI8658 IMU accelerometer & temperature, and BOOT button).

```powershell
mpremote run test/test_esp32_diagnostics.py
```

---

### 2. `test_printer_network.py`
Automated host test to validate port 9100 socket latency, ESC/POS command sequences, and printer availability.

```powershell
python test/test_printer_network.py
```
