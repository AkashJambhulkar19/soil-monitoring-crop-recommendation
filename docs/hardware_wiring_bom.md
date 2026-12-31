# ESP32 Field-Node Hardware Wiring & Bill of Materials (BOM)

This document provides the complete hardware wiring schematic, GPIO pin mapping, electrical safety recommendations, and component parts list for building the physical precision agriculture field node.

---

## 1. Hardware Pinout Table (ESP32-WROOM-32)

| Component | Sensor / Module Pin | ESP32 GPIO | Operating Voltage | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Capacitive Soil Moisture** | VCC | 3.3V | 3.3V DC | Corrosion-resistant capacitive v1.2 / v2.0 |
| | GND | GND | 0V | Common ground |
| | AOUT | **GPIO 34** (ADC1_CH6) | 0 - 3.0V | Input-only analog pin (ADC1) |
| **DHT22 (AM2302)** | VCC | 3.3V | 3.3V - 5V DC | Air temperature & relative humidity |
| | GND | GND | 0V | Common ground |
| | DATA | **GPIO 4** | 3.3V | Requires 4.7kΩ pull-up resistor to 3.3V |
| **Water Flow Sensor (YF-S201)** | VCC | 5V | 5V DC | Hall-effect pulse counter ($450\text{ pulses/L}$) |
| | GND | GND | 0V | Common ground |
| | SIGNAL | **GPIO 18** | 3.3V | **Requires voltage divider (1kΩ / 2kΩ)** to drop 5V to 3.3V |
| **Opto-Isolated Relay Module** | VCC | 5V | 5V DC | 1-channel relay module with JD-VCC isolation |
| | GND | GND | 0V | Common ground |
| | IN | **GPIO 25** | 3.3V | Active-LOW or Active-HIGH digital output |
| **Status LED (Network/Status)** | Anode (+) | **GPIO 2** | 3.3V | Onboard / external LED with 330Ω resistor |
| | Cathode (-) | GND | 0V | Common ground |

---

## 2. Electrical Safety & Relay Protection

> [!CAUTION] **High-Power Farm Pump Isolation**
> When controlling a 230V AC agricultural monoblock pump (1 HP - 5 HP):
> 1. **Never switch the motor load directly with the small 5V PCB relay.**
> 2. The ESP32 5V relay must **only energize the coil of an industrial magnetic contactor / DOL starter** rated for inductive motor loads (AC-3 duty).
> 3. Use an **RC snubber network** (0.1µF 630V capacitor + 100Ω 2W resistor) or MOV across relay contacts to suppress inductive voltage spikes that can freeze or reset the ESP32.
> 4. Ensure the ESP32 enclosure is rated **IP65** or higher for outdoor farm environments to protect against monsoon rain, dust, and insects.

---

## 3. Bill of Materials (BOM) with Indicative Indian Pricing (INR)

| Item # | Component Description | Recommended Model / Spec | Qty | Est. Cost (INR) | Source / Vendor |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | **Microcontroller Board** | ESP32-WROOM-32 Development Board (30-pin) | 1 | ₹350 - ₹450 | Robu.in / Amazon |
| 2 | **Soil Moisture Sensor** | Capacitive Soil Moisture Sensor v1.2 (Corrosion Resistant) | 1 | ₹90 - ₹130 | Robu.in / QuartzComponents |
| 3 | **Air Temp & Humidity** | DHT22 / AM2302 High-Precision Digital Sensor | 1 | ₹250 - ₹320 | ElectronicsComp |
| 4 | **Water Flow Meter** | YF-S201 Hall Effect Flow Sensor (1-30 L/min, 1/2" thread) | 1 | ₹220 - ₹280 | Robu.in |
| 5 | **Relay Module** | 5V 1-Channel Relay Module with Optocoupler Isolation | 1 | ₹60 - ₹90 | Local electronics shop |
| 6 | **Power Supply** | 12V 2A DC Power Adapter (SMPS) | 1 | ₹200 - ₹280 | Local market |
| 7 | **Buck Converter** | LM2596 Step-Down DC-DC Converter (12V $\to$ 5V 2A) | 1 | ₹70 - ₹110 | Robu.in |
| 8 | **Weatherproof Enclosure** | IP65 Waterproof ABS Junction Box ($150 \times 100 \times 70\text{ mm}$) | 1 | ₹180 - ₹250 | Amazon / Local electrical |
| 9 | **Test Pump / Solenoid** | 12V DC R385 Mini Diaphragm Pump or Solenoid Valve (Prototype) | 1 | ₹180 - ₹240 | Robu.in |
| 10 | **Connectors & Passives** | Resistors (4.7kΩ, 1kΩ, 2kΩ, 330Ω), Terminal blocks, Wires | 1 set | ₹100 | Local shop |
| **Total** | **Estimated Prototype Field-Node BOM Cost** | | | **₹1,700 - ₹2,350** | **~$20 - $28 USD** |

---

## 4. Calibration Protocol for Capacitive Soil Moisture

To convert raw ESP32 12-bit ADC readings (`0` to `4095`) into volumetric water content percentage ($0\%$ to $100\%$):
1. **Air Value ($0\%$ Moisture):** Hold the sensor dry in open air. Note the ADC reading (typically $\approx 3100 - 3300$).
2. **Water Value ($100\%$ Moisture):** Submerge the sensor blade in a glass of water up to the maximum immersion line. Note the reading (typically $\approx 1300 - 1500$).
3. **Linear Mapping Formula:**
   $$\text{Moisture \%} = \text{clamp}\left(\frac{\text{ADC}_{\text{air}} - \text{ADC}_{\text{measured}}}{\text{ADC}_{\text{air}} - \text{ADC}_{\text{water}}} \times 100,\, 0,\, 100\right)$$
4. Update `AIR_CALIBRATION_VALUE` and `WATER_CALIBRATION_VALUE` in `firmware/src/main.cpp` or through the mobile app calibration screen.
