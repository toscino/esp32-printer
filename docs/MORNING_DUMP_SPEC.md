# 📰 Morning Dump News Aggregator Protocol & Spec

The **Morning Dump** is a companion service/news aggregator that generates a daily morning briefing tailored for thermal receipt printing.

---

## 🎯 Supported Payload Formats

The ESP32 firmware supports two modes of receiving the Morning Dump:

### Mode 1: Pre-rendered 1-Bit Monochrome BMP (Recommended)
The server generates a ready-to-print 1-bit BMP image containing rendered typography, headlines, weather icons, QR codes, and separators.

- **MIME Type**: `image/bmp` or `application/octet-stream`
- **Color Depth**: 1-bit monochrome (Black / White)
- **Width**:
  - **58mm Printer**: `384 pixels` (48 bytes per row)
  - **80mm Printer**: `576 pixels` (72 bytes per row)
- **Height**: Variable (e.g. 800 to 2000 pixels depending on content length)
- **Row Alignment**: 4-byte padded (standard BMP specification)

#### ESP32 Streaming Pipeline:
1. ESP32 connects to HTTP endpoint.
2. Reads 54-byte BMP header to verify dimensions.
3. Sends ESC/POS `GS v 0` raster header to printer with width/height.
4. Streams image data rows in chunks (e.g. 512 bytes) directly from HTTP socket to Printer TCP port 9100.
5. Sends partial cut command `1D 56 42 00`.

---

### Mode 2: JSON / Text Structured Digest
For low-bandwidth or dynamic on-device rendering, the server returns structured JSON:

```json
{
  "title": "MORNING BRIEFING",
  "date": "2026-08-26",
  "weather": {
    "temp": "72F",
    "condition": "Partly Cloudy",
    "high_low": "78 / 65"
  },
  "headlines": [
    {
      "source": "TechCrunch",
      "title": "Open Source AI Models Reach New Milestone",
      "url": "https://example.com/story1"
    },
    {
      "source": "AP News",
      "title": "Global Markets Rally Following Tech Earnings",
      "url": "https://example.com/story2"
    }
  ],
  "todo": [
    "Review pull requests",
    "Hardware sprint sync @ 10:00 AM"
  ],
  "quote": "Simplicity is prerequisite for reliability. — Edsger W. Dijkstra"
}
```

The ESP32 translates this JSON into native ESC/POS commands (bold titles, centered header, bullet lists, QR code for main story link).

---

## 🛠️ Local Simulation Tool

To test the ESP32 without depending on the live morning dump server, run the mock server:
```powershell
python tools/simulate_morning_dump.py --port 8080
```
This serves a dynamic sample 1-bit BMP receipt and JSON endpoint on your local LAN.
