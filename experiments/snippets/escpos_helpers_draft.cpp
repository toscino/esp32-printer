/**
 * @file escpos_helpers_draft.cpp
 * @brief Draft helper functions for ESC/POS commands and raster bitmap printing.
 * @note Keep experimental functions, alternate implementations, and quirks here.
 */

#include <Arduino.h>
#include <WiFi.h>

namespace JankLab {

    // --- ESC/POS Standard Command Constants ---
    const uint8_t CMD_INIT[]         = {0x1B, 0x40};            // ESC @
    const uint8_t CMD_ALIGN_LEFT[]   = {0x1B, 0x61, 0x00};      // ESC a 0
    const uint8_t CMD_ALIGN_CENTER[] = {0x1B, 0x61, 0x01};      // ESC a 1
    const uint8_t CMD_ALIGN_RIGHT[]  = {0x1B, 0x61, 0x02};      // ESC a 2
    const uint8_t CMD_BOLD_ON[]      = {0x1B, 0x45, 0x01};      // ESC E 1
    const uint8_t CMD_BOLD_OFF[]     = {0x1B, 0x45, 0x00};      // ESC E 0
    const uint8_t CMD_INVERT_ON[]    = {0x1D, 0x42, 0x01};      // GS B 1 (White on Black)
    const uint8_t CMD_INVERT_OFF[]   = {0x1D, 0x42, 0x00};      // GS B 0
    const uint8_t CMD_CUT_PARTIAL[]  = {0x1D, 0x56, 0x01};      // GS V 1
    const uint8_t CMD_CUT_FULL[]     = {0x1D, 0x56, 0x42, 0x00};// GS V 66 0

    /**
     * @brief Print a 1-bit monochrome raster image line using ESC/POS 'GS v 0' command
     * Command syntax: GS v 0 m xL xH yL yH d1...dk
     * m = 0 (normal), 1 (double width), 2 (double height), 3 (quadruple)
     * xL, xH = width in bytes (width_dots / 8)
     * yL, yH = height in dots
     */
    void printRasterBitmap(WiFiClient& client, const uint8_t* bitmapData, uint16_t widthDots, uint16_t heightDots) {
        uint16_t widthBytes = (widthDots + 7) / 8;
        uint8_t xL = widthBytes & 0xFF;
        uint8_t xH = (widthBytes >> 8) & 0xFF;
        uint8_t yL = heightDots & 0xFF;
        uint8_t yH = (heightDots >> 8) & 0xFF;

        uint8_t header[] = {0x1D, 0x76, 0x30, 0x00, xL, xH, yL, yH};
        client.write(header, sizeof(header));
        client.write(bitmapData, widthBytes * heightDots);
    }

    /**
     * @brief Generate and print a QR code using standard ESC/POS GS ( k commands
     */
    void printQRCode(WiFiClient& client, const char* qrText) {
        size_t len = strlen(qrText) + 3;
        uint8_t pL = len & 0xFF;
        uint8_t pH = (len >> 8) & 0xFF;

        // 1. Set model (Model 2)
        uint8_t setModel[] = {0x1D, 0x28, 0x6B, 0x04, 0x00, 0x31, 0x41, 0x32, 0x00};
        client.write(setModel, sizeof(setModel));

        // 2. Set module size (size 6)
        uint8_t setSize[] = {0x1D, 0x28, 0x6B, 0x03, 0x00, 0x31, 0x43, 0x06};
        client.write(setSize, sizeof(setSize));

        // 3. Set error correction level (Level M = 49)
        uint8_t setEC[] = {0x1D, 0x28, 0x6B, 0x03, 0x00, 0x31, 0x45, 0x31};
        client.write(setEC, sizeof(setEC));

        // 4. Store QR data
        uint8_t storeHeader[] = {0x1D, 0x28, 0x6B, pL, pH, 0x31, 0x50, 0x30};
        client.write(storeHeader, sizeof(storeHeader));
        client.print(qrText);

        // 5. Print stored QR code
        uint8_t printCmd[] = {0x1D, 0x28, 0x6B, 0x03, 0x00, 0x31, 0x51, 0x30};
        client.write(printCmd, sizeof(printCmd));
    }
}
