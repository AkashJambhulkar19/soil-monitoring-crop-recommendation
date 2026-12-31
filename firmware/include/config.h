#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>

// Hardware Pin Definitions (ESP32 Dev Module)
#define PIN_SOIL_MOISTURE_ANALOG  34  // ADC1_CH6 (Analog Soil Moisture)
#define PIN_DHT22                 4   // Digital Pin for Air Temp & Humidity
#define PIN_DS18B20               15  // OneWire Soil Temperature Pin
#define PIN_FLOW_SENSOR           13  // Interrupt pin for Water Flow Pulse Counter
#define PIN_RELAY_PUMP            18  // Opto-isolated Relay (Active LOW / HIGH configurable)
#define PIN_MANUAL_OVERRIDE_SW    19  // Physical toggle button for manual override
#define PIN_LED_STATUS            2   // On-board status LED (Blinks on WiFi, Solid when pump active)

// Calibration Constants (Stored in NVS, defaults here)
#define DEFAULT_CALIB_DRY_RAW     3200 // ADC value in air (100% dry)
#define DEFAULT_CALIB_WET_RAW     1400 // ADC value in water (100% wet)

// Irrigation Safety Limits
#define MAX_RUN_TIME_SECONDS      1800 // 30 minutes safety shutoff
#define COOLDOWN_SECONDS          900  // 15 minutes minimum wait between cycles
#define TELEMETRY_INTERVAL_MS     300000 // 5 minutes standard interval (300,000 ms)

// Modes
enum IrrigationMode {
    MODE_MANUAL = 0,
    MODE_SCHEDULED = 1,
    MODE_AUTOMATIC = 2
};

struct NodeConfig {
    char nodeId[32];
    char farmUid[64];
    char plotId[32];
    float moistureThresholdPct; // Local threshold for autonomous control
    IrrigationMode mode;
    uint32_t maxRunTimeSec;
    uint32_t cooldownSec;
    int calibDryRaw;
    int calibWetRaw;
    float flowPulsePerLiter;
};

#endif // CONFIG_H
