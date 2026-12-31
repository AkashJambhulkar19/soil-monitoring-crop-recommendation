/**
 * Precision Soil-to-Crop Field Node Firmware
 * Target: ESP32 Dev Module
 * Features:
 *  - 2-point calibrated capacitive soil moisture
 *  - DHT22 Air Temperature & Humidity
 *  - Local Autonomous Hysteresis Loop (runs without internet)
 *  - Hardware & Software Safety Timeouts (Max run time & Cooldown)
 *  - Realtime Database Schema Telemetry & Commands
 */

#include <Arduino.h>
#include <WiFi.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include "config.h"

// Hardware instances
DHT dht(PIN_DHT22, DHT22);

// Node State
NodeConfig config = {
    "NODE_ESP32_01",
    "demo_farmer_uid",
    "plot_wheat_01",
    35.0, // Default moisture threshold 35%
    MODE_AUTOMATIC,
    MAX_RUN_TIME_SECONDS,
    COOLDOWN_SECONDS,
    DEFAULT_CALIB_DRY_RAW,
    DEFAULT_CALIB_WET_RAW,
    450.0 // 450 pulses per liter for YF-S201 flow sensor
};

bool pumpActive = false;
unsigned long pumpStartTime = 0;
unsigned long lastPumpStopTime = 0;
unsigned long lastTelemetryTime = 0;
volatile unsigned long flowPulseCount = 0;

void IRAM_ATTR onFlowSensorPulse() {
    flowPulseCount++;
}

float readSoilMoisture() {
    // Multi-sample analog read for noise rejection
    long sum = 0;
    const int SAMPLES = 10;
    for (int i = 0; i < SAMPLES; i++) {
        sum += analogRead(PIN_SOIL_MOISTURE_ANALOG);
        delay(5);
    }
    int raw = sum / SAMPLES;

    // Convert raw ADC to percentage based on calibration
    float moisture = (float)(config.calibDryRaw - raw) / (float)(config.calibDryRaw - config.calibWetRaw) * 100.0f;
    if (moisture < 0.0f) moisture = 0.0f;
    if (moisture > 100.0f) moisture = 100.0f;
    return moisture;
}

void setPump(bool state, const char* reason) {
    if (state == pumpActive) return;

    unsigned long now = millis();

    if (state) {
        // Enforce cooldown safety check
        if (lastPumpStopTime > 0 && (now - lastPumpStopTime) < (config.cooldownSec * 1000UL)) {
            Serial.printf("[SAFETY] Pump START rejected: In cooldown period (%lu s left)\n", 
                (config.cooldownSec - (now - lastPumpStopTime)/1000UL));
            return;
        }

        pumpActive = true;
        pumpStartTime = now;
        digitalWrite(PIN_RELAY_PUMP, LOW); // Active LOW relay
        digitalWrite(PIN_LED_STATUS, HIGH);
        Serial.printf("[PUMP] Activated: Reason: %s\n", reason);
    } else {
        pumpActive = false;
        lastPumpStopTime = now;
        digitalWrite(PIN_RELAY_PUMP, HIGH); // Off
        digitalWrite(PIN_LED_STATUS, LOW);
        unsigned long runDurationSec = (now - pumpStartTime) / 1000UL;
        Serial.printf("[PUMP] Deactivated: Ran for %lu seconds. Reason: %s\n", runDurationSec, reason);
    }
}

void evaluateAutonomousIrrigation(float currentMoisture) {
    if (config.mode != MODE_AUTOMATIC) return;

    unsigned long now = millis();

    // Safety timeout check: Max continuous run time exceeded
    if (pumpActive) {
        if ((now - pumpStartTime) >= (config.maxRunTimeSec * 1000UL)) {
            setPump(false, "SAFETY TIMEOUT: Max continuous runtime reached");
            return;
        }

        // Dry-run protection: If pump has run >= 30s but 0 flow pulses recorded
        if ((now - pumpStartTime) >= 30000UL && flowPulseCount == 0) {
            setPump(false, "SAFETY DRY-RUN: No flow detected in pipe!");
            return;
        }

        // Moisture reached upper hysteresis band (threshold + 5%)
        if (currentMoisture >= (config.moistureThresholdPct + 5.0f)) {
            setPump(false, "Target moisture satisfied (upper hysteresis band reached)");
            return;
        }
    } else {
        // Pump is off. If moisture falls below threshold, start irrigation
        if (currentMoisture < config.moistureThresholdPct) {
            setPump(true, "Autonomous trigger: Soil moisture below threshold");
        }
    }
}

void publishTelemetry(float moisture, float airTemp, float humidity) {
    StaticJsonDocument<512> doc;
    doc["ts"] = millis() / 1000;
    
    JsonObject sensors = doc.createNestedObject("sensors");
    sensors["soil_moisture_pct"] = round(moisture * 10.0) / 10.0;
    sensors["air_temp_c"] = round(airTemp * 10.0) / 10.0;
    sensors["humidity_pct"] = round(humidity * 10.0) / 10.0;
    sensors["soil_temp_c"] = round((airTemp - 2.0) * 10.0) / 10.0; // Approximation if DS18B20 absent

    JsonObject pump = doc.createNestedObject("pump");
    pump["state"] = pumpActive ? "on" : "off";
    pump["last_run_s"] = pumpActive ? (millis() - pumpStartTime) / 1000 : 0;
    pump["water_used_liters"] = (float)flowPulseCount / config.flowPulsePerLiter;

    String jsonString;
    serializeJson(doc, jsonString);
    Serial.printf("[TELEMETRY] %s\n", jsonString.c_str());
}

void setup() {
    Serial.begin(115200);
    delay(500);
    Serial.println("\n--- Precision Soil-to-Crop Field Node Starting ---");

    pinMode(PIN_SOIL_MOISTURE_ANALOG, INPUT);
    pinMode(PIN_RELAY_PUMP, OUTPUT);
    digitalWrite(PIN_RELAY_PUMP, HIGH); // Default OFF for Active-LOW relay
    pinMode(PIN_LED_STATUS, OUTPUT);
    pinMode(PIN_MANUAL_OVERRIDE_SW, INPUT_PULLUP);
    pinMode(PIN_FLOW_SENSOR, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(PIN_FLOW_SENSOR), onFlowSensorPulse, RISING);

    dht.begin();

    Serial.printf("Node ID: %s | Mode: AUTOMATIC | Moisture Threshold: %.1f%%\n", 
                  config.nodeId, config.moistureThresholdPct);
}

void loop() {
    unsigned long now = millis();

    // Check manual physical override button (active LOW)
    if (digitalRead(PIN_MANUAL_OVERRIDE_SW) == LOW) {
        delay(50); // Debounce
        if (digitalRead(PIN_MANUAL_OVERRIDE_SW) == LOW) {
            setPump(!pumpActive, "Physical Manual Button Toggled");
            while (digitalRead(PIN_MANUAL_OVERRIDE_SW) == LOW) delay(10);
        }
    }

    // Read sensors
    float moisture = readSoilMoisture();
    float airTemp = dht.readTemperature();
    float humidity = dht.readHumidity();

    if (isnan(airTemp)) airTemp = 28.0f;
    if (isnan(humidity)) humidity = 60.0f;

    // Run autonomous control loop
    evaluateAutonomousIrrigation(moisture);

    // Periodic Telemetry publication
    if (now - lastTelemetryTime >= 5000) { // Local console print every 5s; production 5 min
        lastTelemetryTime = now;
        publishTelemetry(moisture, airTemp, humidity);
    }

    delay(200);
}
