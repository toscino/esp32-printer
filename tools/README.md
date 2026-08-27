# 🛠️ Reusable Host PC Utilities (`tools/`)

This directory contains standalone Python utilities designed to run on your host PC (Windows/macOS/Linux) to test printers, generate assets, and simulate backend services without needing to flash the ESP32.

---

## 🧰 Available Utilities

### 1. `windows_print_test.py`
Direct PC-to-Network-Printer tester over raw TCP port 9100.

```powershell
# Interactive Menu
python tools/windows_print_test.py

# Direct Quick Commands
python tools/windows_print_test.py --check
python tools/windows_print_test.py --receipt
python tools/windows_print_test.py --text "Hello world"
python tools/windows_print_test.py --qr "https://github.com/toscino/esp32-printer"
python tools/windows_print_test.py --cut
```

---

### 2. `simulate_morning_dump.py`
Lightweight local HTTP server simulating your morning news aggregator endpoint on your LAN.

```powershell
python tools/simulate_morning_dump.py --port 8080
```
- Serves 1-bit BMP at: `http://<YOUR_PC_IP>:8080/morning_dump.bmp`
- Serves JSON briefing at: `http://<YOUR_PC_IP>:8080/morning_dump.json`

---

### 3. `generate_test_bmp.py`
Generates monochrome 1-bit BMP sample images (384px or 576px wide) with test patterns, headers, and barcodes.

```powershell
python tools/generate_test_bmp.py --width 384 --output assets/sample_receipt.bmp
```
