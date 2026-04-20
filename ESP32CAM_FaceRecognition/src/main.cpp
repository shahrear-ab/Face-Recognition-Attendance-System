// main.cpp
#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <esp32cam.h>
#include "wifi_secrets.h" // Include the secrets file

WebServer server(80);

// Define camera resolutions
static auto loRes = esp32cam::Resolution::find(320, 240);
static auto midRes = esp32cam::Resolution::find(350, 530);
static auto hiRes = esp32cam::Resolution::find(800, 600);

// Function to capture and serve JPEG
void serveJpg() {
    auto frame = esp32cam::capture();
    if (frame == nullptr) {
        Serial.println("CAPTURE FAIL");
        server.send(503, "", "");
        return;
    }
    Serial.printf("CAPTURE OK %dx%d %db\n", 
                  frame->getWidth(), 
                  frame->getHeight(),
                  static_cast<int>(frame->size()));
    
    server.setContentLength(frame->size());
    server.send(200, "image/jpeg");
    WiFiClient client = server.client();
    frame->writeTo(client);
}

// Handler for low resolution
void handleJpgLo() {
    if (!esp32cam::Camera.changeResolution(loRes)) {
        Serial.println("SET-LO-RES FAIL");
    }
    serveJpg();
}

// Handler for high resolution
void handleJpgHi() {
    if (!esp32cam::Camera.changeResolution(hiRes)) {
        Serial.println("SET-HI-RES FAIL");
    }
    serveJpg();
}

// Handler for medium resolution
void handleJpgMid() {
    if (!esp32cam::Camera.changeResolution(midRes)) {
        Serial.println("SET-MID-RES FAIL");
    }
    serveJpg();
}

void setup() {
    Serial.begin(115200);
    Serial.println();
    delay(1000);
    
    // Connect to WiFi
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    
    Serial.print("Connecting to WiFi");
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.println("\nWiFi connected");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    delay(1000);
    
    // Initialize camera
    {
        using namespace esp32cam;
        
        Config cfg;
        cfg.setPins(pins::AiThinker);
        cfg.setResolution(hiRes);
        cfg.setJpeg(80);
        cfg.setBufferCount(2);
        
        bool ok = Camera.begin(cfg);
        if (!ok) {
            Serial.println("Camera initialize FAILURE!");
            delay(5000);
            ESP.restart();
        }
        Serial.println("Camera initialize SUCCESS");
    }
    
    // Setup HTTP endpoints
    server.on("/cam-lo.jpg", handleJpgLo);
    server.on("/cam-mid.jpg", handleJpgMid);
    server.on("/cam-hi.jpg", handleJpgHi);
    
    server.begin();
    
    Serial.println("HTTP server started");
    Serial.println("Available endpoints:");
    Serial.println("  http://" + WiFi.localIP().toString() + "/cam-lo.jpg");
    Serial.println("  http://" + WiFi.localIP().toString() + "/cam-mid.jpg");
    Serial.println("  http://" + WiFi.localIP().toString() + "/cam-hi.jpg");
}

void loop() {
    server.handleClient();
}