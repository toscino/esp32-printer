/**
 * @file main.cpp
 * @brief ESP32-S3 Network Receipt Printer Controller
 * @details Connects to WiFi, communicates with an Ethernet receipt printer
 *          via raw TCP socket (port 9100 / ESC/POS), and fetches remote BMPs to print.
 */

#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include "config.h"

// Client for raw TCP socket communication with the printer
WiFiClient printerClient;

/**
 * @brief Sends raw ESC/POS command bytes to the printer over Ethernet
 */
bool sendRawToPrinter(const uint8_t* data, size_t length) {
    if (!printerClient.connected()) {
        Serial.printf("[PRINTER] Connecting to %s:%d...\n", PRINTER_IP, PRINTER_PORT);
        if (!printerClient.connect(PRINTER_IP, PRINTER_PORT, PRINTER_CONNECT_TIMEOUT_MS)) {
            Serial.println("[PRINTER] Connection failed!");
            return false;
        }
        Serial.println("[PRINTER] Connected successfully.");
    }
    
    size_t written = printerClient.write(data, length);
    printerClient.flush();
    return (written == length);
}

/**
 * @brief Sends standard ESC/POS initialization and a quick self-test page
 */
void printTestReceipt() {
    Serial.println("[PRINTER] Sending test receipt...");
    
    // ESC @ : Initialize printer
    const uint8_t ESC_INIT[] = {0x1B, 0x40};
    // ESC a 1 : Center align
    const uint8_t ESC_ALIGN_CENTER[] = {0x1B, 0x61, 0x01};
    // ESC a 0 : Left align
    const uint8_t ESC_ALIGN_LEFT[] = {0x1B, 0x61, 0x00};
    // ESC ! 0x10 : Double height font
    const uint8_t ESC_DOUBLE_HEIGHT[] = {0x1B, 0x21, 0x10};
    // ESC ! 0x00 : Normal font
    const uint8_t ESC_NORMAL[] = {0x1B, 0x21, 0x00};
    // GS V 66 0 : Feed paper & Cut (if cutter is present)
    const uint8_t GS_CUT[] = {0x1D, 0x56, 0x42, 0x03};

    if (!printerClient.connect(PRINTER_IP, PRINTER_PORT, PRINTER_CONNECT_TIMEOUT_MS)) {
        Serial.println("[PRINTER] Error connecting for test print!");
        return;
    }

    sendRawToPrinter(ESC_INIT, sizeof(ESC_INIT));
    sendRawToPrinter(ESC_ALIGN_CENTER, sizeof(ESC_ALIGN_CENTER));
    sendRawToPrinter(ESC_DOUBLE_HEIGHT, sizeof(ESC_DOUBLE_HEIGHT));
    
    printerClient.println("ESP32 RECEIPT PRINTER");
    
    sendRawToPrinter(ESC_NORMAL, sizeof(ESC_NORMAL));
    printerClient.println("================================");
    sendRawToPrinter(ESC_ALIGN_LEFT, sizeof(ESC_ALIGN_LEFT));
    
    printerClient.printf("IP: %s\n", WiFi.localIP().toString().c_str());
    printerClient.printf("MAC: %s\n", WiFi.macAddress().c_str());
    printerClient.printf("Free Heap: %u bytes\n", ESP.getFreeHeap());
    printerClient.println("--------------------------------");
    printerClient.println("Ready to fetch & print BMP images.");
    printerClient.println("--------------------------------\n\n");
    
    sendRawToPrinter(GS_CUT, sizeof(GS_CUT));
    printerClient.stop();
    
    Serial.println("[PRINTER] Test receipt sent.");
}

/**
 * @brief Connects to the local WiFi network
 */
void connectWiFi() {
    Serial.printf("[WIFI] Connecting to %s", WIFI_SSID);
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 30) {
        delay(500);
        Serial.print(".");
        attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\n[WIFI] Connected!");
        Serial.printf("[WIFI] IP Address: %s\n", WiFi.localIP().toString().c_str());
    } else {
        Serial.println("\n[WIFI] Failed to connect! Check credentials in include/credentials.h");
    }
}

void setup() {
    Serial.begin(115200);
    // Allow USB CDC time to attach on S3
    delay(1500);
    
    Serial.println("\n==========================================");
    Serial.println("   ESP32-S3 Network Receipt Printer");
    Serial.println("==========================================");

    connectWiFi();

    if (WiFi.status() == WL_CONNECTED) {
        // Uncomment to run test print on boot:
        // printTestReceipt();
    }
}

void loop() {
    // Main loop: polling, button presses, MQTT/Web server triggers, or serial commands
    delay(100);
}
