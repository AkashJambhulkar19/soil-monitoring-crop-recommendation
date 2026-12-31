# Precision Soil-to-Crop Advisory System - System Architecture

```mermaid
graph TD
    subgraph Farmer_Layer["Farmer Edge / Field Layer"]
        ESP32["ESP32 Field Node (Microcontroller)<br/>- FreeRTOS Dual Core<br/>- Autonomous Irrigation Loop<br/>- Safety Interlocks (30m Max, 15m Cooldown)"]
        Sensors["Soil & Environmental Sensors<br/>- Capacitive Moisture (ADC 0-3.3V)<br/>- DHT22 (Temp & RH)<br/>- YF-S201 Water Flow Pulse Counter"]
        Actuator["Actuation Subsystem<br/>- Opto-Isolated 5V Relay<br/>- 12V DC Submersible Pump / Solenoid Valve"]
        Phone["Flutter Mobile Application (Android)<br/>- Multilingual (EN, HI, MR)<br/>- Offline-First Local Cache<br/>- Riverpod State & FL_Chart UI"]
        Camera["Leaf Camera Scanner<br/>- On-device TFLite MobileNetV2<br/>- Confidence Threshold (0.60)"]
    end

    subgraph Connectivity["Edge & Field Connectivity"]
        BLE["BLE 4.2 GATT Provisioning<br/>Service UUID: 0xFF01"]
        WiFi["2.4 GHz 802.11 b/g/n WiFi<br/>Direct Internet Uplink"]
        QR["QR Code Visual Pairing<br/>Node ID, MAC & Nonce"]
    end

    subgraph Firebase_Cloud["Firebase Cloud Infrastructure"]
        Auth["Firebase Authentication<br/>Direct Farmer Profile Setup"]
        Firestore["Cloud Firestore (Document DB)<br/>- /farmers/{uid}<br/>- /plots/{plotId}<br/>- /calendar/{taskId}<br/>- /farmer_logs/{logId}"]
        RTDB["Realtime Database (Low Latency)<br/>- /nodes/{nodeId}/telemetry<br/>- /nodes/{nodeId}/commands<br/>- /nodes/{nodeId}/status"]
        Functions["Cloud Functions (TypeScript)<br/>- Weather Sync Cron (6h)<br/>- Push Notifications (FCM)<br/>- Node Offline Heartbeat Monitor"]
        FCM["Firebase Cloud Messaging<br/>Push Alerts & Irrigation Reminders"]
    end

    subgraph External_APIs["Agronomic & External Cloud APIs"]
        OpenMeteo["Open-Meteo REST API<br/>7-Day Forecast & Hourly Rainfall (mm)"]
        SoilGrids["ISRIC SoilGrids REST API<br/>Fallback Regional Soil Layer (Labelled)"]
    end

    subgraph Core_Engines["Precision Agronomic Engines"]
        UnitService["Unit Normalization Engine<br/>Converts Acre, Bigha, Guntha to Hectares"]
        FertEngine["Fertilizer Optimization Engine<br/>N-P2O5-K2O Deficit, DAP N-Credit, Lime/Gypsum"]
        CalEngine["Dynamic Calendar Rescheduling Engine<br/>Rainfall, Humidity & Soil Moisture Adaptive"]
        RiskEngine["Rule-based Microclimate Disease Engine<br/>Temp & RH Epidemiological Thresholds"]
    end

    %% Connections
    Sensors -->|Analog & Digital Readings| ESP32
    ESP32 -->|Controls High-Side Coil| Actuator
    ESP32 -->|Publishes Telemetry (5 min)| RTDB
    RTDB -->|Syncs Actuator Commands| ESP32
    ESP32 -.->|Offline Autonomous Loop| Actuator

    Phone -.->|BLE Provisioning| BLE
    BLE -.-> ESP32
    Phone -.->|QR Scan| QR

    Phone -->|Reads & Writes| Firestore
    Phone -->|Real-time Stream| RTDB
    Phone -->|Captures Photo| Camera

    Functions -->|Triggers Push Notification| FCM
    FCM -->|Delivers Notification| Phone
    Functions -->|Polls 7-Day Forecast| OpenMeteo
    Phone -->|Queries Regional Fallback| SoilGrids

    Phone --> UnitService
    Phone --> FertEngine
    Phone --> CalEngine
    Phone --> RiskEngine
```

---

## Architecture Description

### 1. Edge & Embedded Layer (ESP32)
- **Autonomous Operation:** The field node runs an offline decision loop (`tools/device_simulator.py` / `firmware/src/main.cpp`). If connectivity to Firebase is severed, the node maintains pump control based on soil moisture thresholds without stalling.
- **Fail-Safe Interlocks:**
  1. Maximum continuous run time: **30 minutes** (hardware watchdog cutoff).
  2. Mandatory rest cooldown: **15 minutes** before restart.
  3. Dry-run motor protection: trips and shuts down if water flow sensor registers $0\text{ pulses}$ after $30\text{ seconds}$.

### 2. Cloud Infrastructure (Firebase)
- **Cloud Firestore:** Stores persistent farmer profiles, plot boundaries, soil chemical test records, agricultural calendars, and harvest yield logs.
- **Realtime Database (RTDB):** High-speed telemetry ingestion (`/nodes/{nodeId}/telemetry`) and cloud command dispatching (`/nodes/{nodeId}/commands`).
- **Security Isolation:** Strict security rules (`firestore.rules` and `database.rules.json`) guarantee that farmers cannot read or manipulate another farmer's plots or actuator commands.

### 3. Precision Agronomic Layer
- **Mode A (Soil-to-Crop Advisory):** Evaluates soil test metrics ($\text{N, P, K, pH, EC}$) and agro-climatic conditions against ICAR package-of-practice thresholds.
- **Mode B (Crop Feasibility & Gap Analysis):** Calculates exact element deficits ($N, P_2O_5, K_2O$), applies DAP Nitrogen credits ($18\%\text{ N}$ supplied by DAP reduces Urea requirement), and scales inputs to normalized hectares.
- **Mode C (In-Season Telemetry & Dynamic Calendar):** Integrates live Open-Meteo rainfall forecasts and ESP32 soil moisture to reschedule irrigation events, preventing waterlogging and disease.
