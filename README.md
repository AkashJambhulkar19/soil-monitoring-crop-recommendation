# Kisan Precision Advisory: Smart Soil-to-Crop & Field Monitoring System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Build Status](https://img.shields.io/badge/CI%20Unit%20Tests-43%20Passed-brightgreen.svg)](file:///tests/)
[![Target](https://img.shields.io/badge/Target-Indian%20Smallholder%20Farmers-orange.svg)]()

A complete end-to-end precision agriculture advisory and automation platform designed for Indian smallholder farmers. Built for a final-year Electronics and Communication Engineering (ECE) capstone project.

---

## 🌟 Key Features

1. **Frictionless Farmer Onboarding (F1, F2):** Direct non-OTP registration with multilingual support (English, Hindi, Marathi). Supports regional land unit conversions (Acre, Hectare, Guntha, and state-specific Bigha factors).
2. **Precision Soil-to-Crop Recommendation (Mode A - F3):** Evaluates soil health card parameters ($\text{N, P, K, pH, EC}$) against ICAR agro-climatic requirements, with labeled fallback estimates from ISRIC SoilGrids REST API.
3. **Feasibility & Fertilizer Optimization (Mode B - F4):** Calculates exact nutrient deficits ($N, P_2O_5, K_2O$), credits Nitrogen supplied by DAP ($18\%\text{ N}$), applies agricultural lime for acidic soils ($\text{pH} < 6.0$), and restricts Gypsum strictly to sodic soils ($\text{ESP} > 15\%$).
4. **Dynamic Season Calendar & Alerts (F5, F6):** Generates full season timelines with weather-adaptive rescheduling (skips irrigation if rainfall $\ge 10\text{ mm}$ is forecast, reschedules chemical sprays under high wind/rain, and raises disease scouting alerts during prolonged humidity).
5. **Smart Field-Node Irrigation Control (F7, F9):** Controls an ESP32 edge node via Firebase Realtime Database with 3 modes (Manual, Scheduled, Automatic) backed by hardware safety interlocks (30m max runtime, 15m cooldown, dry-run protection).
6. **Plant Disease Diagnostics (F8):** On-device vision diagnostics powered by MobileNetV2 with strict confidence gating ($< 0.60$ suppresses treatments) and dataset boundary enforcement (referring Wheat & Rice growers to local KVKs).

---

## 📂 Repository Structure

```
├── app/                  # Flutter mobile application (Android-first, Riverpod, fl_chart)
├── functions/            # Firebase Cloud Functions (TypeScript)
├── firmware/             # ESP32 PlatformIO firmware project (C++)
├── ml/                   # Machine Learning models, training scripts & evaluation reports
│   ├── crop_model/       # Crop recommendation model & Kaggle critique
│   └── disease_model/    # MobileNetV2 transfer learning & field photo test
├── data/                 # Agronomic knowledge base (Crops, Fertilizers, Diseases, Units)
├── tools/                # Agronomic engines & zero-hardware device simulator
├── docs/                 # System architecture, setup guide, and hardware BOM
├── tests/                # Automated CI test suite (43 passing unit tests)
└── run_tests.py          # Master CI test runner
```

---

## 🚀 Quick Start Guide

### 1. Run Master CI Test Suite
Verify that all unit conversions, agronomic calculations, and simulator loops pass:
```bash
python run_tests.py
```

### 2. Run Device Simulator (Zero-Hardware Mode)
Simulate an ESP32 field node publishing soil moisture telemetry and responding to cloud commands:
```bash
python tools/device_simulator.py --node-id NODE_TEST_01 --interval 5
```

### 3. Launch Flutter Mobile App
```bash
cd app
flutter pub get
flutter run -d android
```

---

## ⚠️ Agronomic Disclaimers & Placeholder Verification Notice

> [!IMPORTANT]
> **Advisory only. Confirm with your local Krishi Vigyan Kendra (KVK) / soil testing lab.**
> All fertilizer recommendations, crop requirements, and disease treatment thresholds in `/data/*.json` are starter estimates marked with `"verified": false` and `"source": "placeholder"`. They must be validated against state agricultural university package-of-practices before field deployment.

---

## 📑 Detailed Documentation
- [System Architecture Diagram](file:///c:/Users/akash/Downloads/Soil%20monitoring/docs/architecture_diagram.md)
- [Complete Setup & Deployment Guide](file:///c:/Users/akash/Downloads/Soil%20monitoring/docs/setup_guide.md)
- [ESP32 Hardware Wiring & Bill of Materials](file:///c:/Users/akash/Downloads/Soil%20monitoring/docs/hardware_wiring_bom.md)
- [Worked Fertilizer Test Case Validation](file:///c:/Users/akash/Downloads/Soil%20monitoring/tests/test_fertilizer_engine.py)
