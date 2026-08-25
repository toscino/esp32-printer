# 🧾 ESC/POS Protocol & Raster Bitmap Cheatsheet

Receipt printers (Epson, Star, Xprinter, Munbyn, etc.) accept raw bytes over TCP port 9100.

---

## 🛠️ Essential Control Commands

| Function | Hex Bytes | ASCII | Description |
|---|---|---|---|
| **Initialize** | `1B 40` | `ESC @` | Reset printer to defaults |
| **Line Feed** | `0A` | `LF` | Print buffer and feed 1 line |
| **Feed N Lines** | `1B 64 [n]` | `ESC d [n]` | Feed `n` lines |
| **Align Left** | `1B 61 00` | `ESC a 0` | Left alignment |
| **Align Center** | `1B 61 01` | `ESC a 1` | Center alignment |
| **Align Right** | `1B 61 02` | `ESC a 2` | Right alignment |
| **Bold On** | `1B 45 01` | `ESC E 1` | Enable bold font |
| **Bold Off** | `1B 45 00` | `ESC E 0` | Disable bold font |
| **Double Height** | `1B 21 10` | `ESC ! 0x10` | Enlarge text vertically |
| **Double Width** | `1B 21 20` | `ESC ! 0x20` | Enlarge text horizontally |
| **Double Height+Width**| `1B 21 30` | `ESC ! 0x30` | 2x size in both dimensions |
| **Invert (White/Black)**| `1D 42 01` | `GS B 1` | Black background, white text |
| **Full Cut** | `1D 56 41 00` | `GS V 65 0` | Cut paper with feeding |
| **Partial Cut** | `1D 56 42 00` | `GS V 66 0` | Partial cut with feed |

---

## 🖼️ Raster Bit Image Printing (`GS v 0`)

The standard way to print bitmap images in modern receipt printers is the **Raster Bit Image** command:

```text
GS v 0 m xL xH yL yH [data...]
Hex: 1D 76 30 [m] [xL] [xH] [yL] [yH] [d1 ... dk]
```

- `m`: Density mode (usually `0x00` for normal density)
- `xL, xH`: Number of bytes per horizontal line (`width_pixels / 8`).
  - E.g. For 384-dot (58mm) printer: `384 / 8 = 48 bytes` -> `xL = 48 (0x30)`, `xH = 0 (0x00)`
  - E.g. For 576-dot (80mm) printer: `576 / 8 = 72 bytes` -> `xL = 72 (0x48)`, `xH = 0 (0x00)`
- `yL, yH`: Number of vertical dots (height).
  - E.g. For 240 height: `yL = 240 (0xF0)`, `yH = 0 (0x00)`
- `[data]`: Uncompressed 1-bit monochrome data (`1` = black dot printed, `0` = white paper).

---

## ⚠️ Common Thermal Printer Quirks

1. **Inverted BMP polarity**: Standard Windows 1-bit BMP palettes often store `0 = Black`, `1 = White`. Thermal printers expect `1 = Burn dot (Black)`, `0 = Leave blank (White)`. You may need to invert bytes (`~byte`).
2. **Bottom-up BMP storage**: Windows BMP files are stored bottom-row-first unless the height is negative. To stream-print directly without buffering the entire image into ESP32 RAM, either generate top-down BMPs or stream reverse rows.
3. **Buffer Underflow**: If streaming over WiFi, send chunks (e.g. 512–1024 bytes) so the printer printhead doesn't stutter.
