# Kisan Precision Advisory System - Setup & Deployment Guide

This guide describes how to configure, test, and run the complete precision agriculture system, including the Flutter mobile application, Firebase backend, device simulator, and firmware.

---

## Prerequisites

1. **Python:** Version 3.10+ (tested with Python 3.13) with required dependencies:
   ```bash
   pip install scikit-learn numpy scipy requests
   ```
2. **Flutter SDK:** Version 3.16+ (Dart 3.2+) with Android SDK.
3. **Node.js & Firebase CLI:** Node 18+ (for Cloud Functions):
   ```bash
   npm install -g firebase-tools
   ```
4. **PlatformIO:** Installed via VS Code extension or CLI (for ESP32 firmware compilation).

---

## 1. Firebase Backend Setup

### A. Create Firebase Project
1. Go to the [Firebase Console](https://console.firebase.google.com/) and create a new project named `kisan-precision-advisory`.
2. Enable **Firestore Database** in test/production mode.
3. Enable **Realtime Database** (RTDB).
4. Enable **Firebase Cloud Messaging** (FCM).

### B. Deploy Rules & Cloud Functions
1. Log in to Firebase:
   ```bash
   firebase login
   ```
2. Deploy Firestore and Realtime Database rules:
   ```bash
   firebase deploy --only firestore:rules,database
   ```
3. Deploy Cloud Functions:
   ```bash
   cd functions
   npm install
   npm run build
   firebase deploy --only functions
   cd ..
   ```

### C. Environment Configuration
Copy `.env.example` to `.env` in the root directory:
```bash
cp .env.example .env
```
Fill in your Firebase project IDs and database URLs.

---

## 2. Running Without Hardware (Device Simulator)

The system includes a zero-hardware device simulator (`tools/device_simulator.py`) simulating an ESP32 node measuring soil moisture physics and responding to cloud commands.

### Start the Simulator:
```bash
python tools/device_simulator.py --node-id NODE_TEST_01 --interval 5
```
- Telemetry outputs will be displayed every 5 seconds.
- You can simulate rain by typing commands or sending MQTT/RTDB updates.
- Test the autonomous low-moisture pump activation and 15-minute cooldown enforcement in real time.

---

## 3. Running the Flutter Mobile App

1. Ensure the assets directory has the bundled knowledge bases:
   ```bash
   cd app
   flutter pub get
   ```
2. Run on an Android emulator or physical device:
   ```bash
   flutter run -d android
   ```
3. Test key screens:
   - **Language Selection & Profile:** Switch between English, Hindi (हिंदी), and Marathi (मराठी).
   - **Plots Management:** Add a plot in Acres, Bigha (state-specific factor), or Guntha.
   - **Mode A (Crop Recommendation):** Submit soil NPK/pH or use ISRIC SoilGrids fallback.
   - **Mode B (Gap Analysis & Fertilizers):** Select Wheat for 2 acres and verify the worked test case (140.76 kg Urea).
   - **Irrigation Control & Telemetry:** View live soil moisture chart (`fl_chart`) and control the pump.
   - **Leaf Disease Scanner:** Scan leaf photos for Tomato/Potato or view KVK advisory notice for Wheat/Rice.

---

## 4. Running the Master CI Test Suite

Run the master test runner to verify all 43 automated unit and integration tests:
```bash
python run_tests.py
```
Expected output:
```
[SUCCESS] ALL 43 TESTS PASSED SUCCESSFULLY!
   - Worked wheat test case: PASSED
   - Unit conversions: PASSED
   - Data schemas & agronomic rules: PASSED
   - Weather calendar rescheduling: PASSED
   - Security rules: PASSED
   - Crop sanity & gap analysis: PASSED
   - Device telemetry & autonomous loop: PASSED
```
