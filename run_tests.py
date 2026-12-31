#!/usr/bin/env python3
"""
CI Test Runner for Precision Soil-to-Crop Advisory System
Executes all unit tests covering:
 1. Data integrity & agronomic ground rules (data/*.json)
 2. Land unit conversions (Acre, Hectare, Guntha, State-specific Bighas)
 3. Fertilizer calculations & exact Wheat worked test case verification
 4. Dynamic crop calendar rescheduling rules (rain postponement & moisture delay)
 5. Firebase security rules isolation tests
 6. Advisory & gap analysis engine tests
 7. ESP32 device layer & telemetry tests
"""

import sys
import unittest
import os

def main():
    print("=" * 75)
    print("[TEST SUITE] Kisan Precision Advisory System - CI Unit Tests")
    print("=" * 75)

    test_dir = os.path.join(os.path.dirname(__file__), "tests")
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=test_dir, pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 75)
    if result.wasSuccessful():
        print(f"[SUCCESS] ALL {result.testsRun} TESTS PASSED SUCCESSFULLY!")
        print("   - Worked wheat test case: PASSED")
        print("   - Unit conversions: PASSED")
        print("   - Data schemas & agronomic rules: PASSED")
        print("   - Weather calendar rescheduling: PASSED")
        print("   - Security rules: PASSED")
        print("   - Crop sanity & gap analysis: PASSED")
        print("   - Device telemetry & autonomous loop: PASSED")
        print("=" * 75)
        sys.exit(0)
    else:
        print(f"[FAILURE] {len(result.failures)} FAILURE(S), {len(result.errors)} ERROR(S) DETECTED.")
        print("=" * 75)
        sys.exit(1)

if __name__ == "__main__":
    main()
