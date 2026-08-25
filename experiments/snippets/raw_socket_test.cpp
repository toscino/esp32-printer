/**
 * @file raw_socket_test.cpp
 * @brief Standalone scratch snippet: Direct socket test to printer port 9100.
 * @note This is experimental/scratch code.
 */

#include <Arduino.h>
#include <WiFi.h>

const char* ssid = "YOUR_WIFI";
const char* password = "YOUR_PASSWORD";
const char* printer_ip = "192.168.1.200";
const uint16_t printer_port = 9100;

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.println("\nWiFi connected.");

    WiFiClient client;
    if (client.connect(printer_ip, printer_port, 3000)) {
        Serial.println("Connected to printer socket!");
        
        // ESC @ (Init)
        client.write(0x1B);
        client.write(0x40);
        
        // Hello text
        client.println("Hello from raw ESP32 socket test!");
        client.println("--------------------------------");
        
        // Feed 3 lines & Cut: GS V 66 0
        client.write(0x1D);
        client.write(0x56);
        client.write(0x42);
        client.write(0x00);
        
        client.stop();
        Serial.println("Print job sent and connection closed.");
    } else {
        Serial.println("Connection to printer failed.");
    }
}

void loop() {
    delay(1000);
}
