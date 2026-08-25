#pragma once

#include <Arduino.h>

// Include private credentials if present; fallback to placeholder defaults
#if __has_include("credentials.h")
    #include "credentials.h"
#else
    #warning "credentials.h not found! Using placeholder credentials from credentials.example.h"
    #define WIFI_SSID       "YOUR_WIFI_SSID"
    #define WIFI_PASSWORD   "YOUR_WIFI_PASSWORD"
    #define PRINTER_IP      "192.168.1.200"
    #define PRINTER_PORT    9100
    #define IMAGE_URL       "http://example.com/receipt.bmp"
#endif

// ==========================================
// Hardware Configuration (ESP32-S3-Matrix)
// ==========================================
#define MATRIX_LED_PIN      8       // Waveshare ESP32-S3-Matrix RGB data pin
#define MATRIX_NUM_LEDS     64      // 8x8 matrix (64 WS2812 LEDs)
#define STATUS_LED_PIN      2       // Onboard standard LED indicator (if present)

// ==========================================
// Printer Specifications
// ==========================================
// Standard 58mm printer: 384 dots width (48 bytes per line)
// Standard 80mm printer: 576 dots width (72 bytes per line)
#define PRINTER_DOTS_PER_LINE   384
#define PRINTER_LINE_BYTES      (PRINTER_DOTS_PER_LINE / 8)

// ESC/POS Command Timeouts (in ms)
#define PRINTER_CONNECT_TIMEOUT_MS  5000
#define HTTP_FETCH_TIMEOUT_MS       10000
