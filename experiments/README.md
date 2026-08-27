# 🧪 Experiments & Jank Lab (`experiments/`)

This directory is the **Jank Lab**—a dedicated sandbox for scratchpad tests, proof-of-concept experiments, and one-off sensor hacks.

> **Rule of Thumb**: Code in this directory is throwaway or exploratory. Once a feature stabilizes, it is refactored and moved into `src/` (for production firmware), `tools/` (for reusable desktop utilities), or `test/` (for regression testing).

---

## 📁 Directory Structure

- **`snippets/`**: Standalone MicroPython scripts that can be run instantly via `mpremote run experiments/snippets/<file>.py` without flashing to the ESP32 root.
- **`scratchpad/`**: Lab notes, hardware quirks, and test logs.

---

## 🔬 Available Snippets

| Snippet | Description | Run Command |
| :--- | :--- | :--- |
| `micropython_blink_test.py` | Minimal 10-line NeoPixel matrix blink test | `mpremote run experiments/snippets/micropython_blink_test.py` |
| `micropython_i2c_scan.py` | Quick I2C bus scan | `mpremote run experiments/snippets/micropython_i2c_scan.py` |
| `micropython_color_tilt.py` | Maps board tilt directly to RGB colors | `mpremote run experiments/snippets/micropython_color_tilt.py` |
| `color_wheel_test.py` | Smooth HSV rainbow color wheel animation | `mpremote run experiments/snippets/color_wheel_test.py` |
| `axis_direction_test.py` | Visualizes X/Y/Z tilt vector on LED matrix | `mpremote run experiments/snippets/axis_direction_test.py` |
| `tap_text_scroll.py` | Double-tap detection scrolling text | `mpremote run experiments/snippets/tap_text_scroll.py` |
