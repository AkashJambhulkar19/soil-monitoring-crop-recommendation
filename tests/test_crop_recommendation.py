import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from crop_recommendation_engine import CropRecommendationEngine

class TestCropRecommendationEngine(unittest.TestCase):
    def setUp(self):
        self.engine = CropRecommendationEngine()

    def test_dynamic_response_to_acidic_soil(self):
        """
        Validates that entered acidic pH 5.2 dynamically boosts Potato/Rice
        and penalizes Wheat (which requires pH 6.0-7.5).
        """
        results = self.engine.evaluate_all_crops(
            soil_ph=5.2,
            soil_n=90.0,
            soil_p=40.0,
            soil_k=50.0,
            season="rabi",
            temperature_c=20.0,
            water_access_mm=550.0
        )

        # Potato optimum is 5.0-6.5 -> should have a high score
        potato_res = next((r for r in results if r["crop_id"] == "potato"), None)
        wheat_res = next((r for r in results if r["crop_id"] == "wheat"), None)

        self.assertIsNotNone(potato_res)
        self.assertIsNotNone(wheat_res)
        self.assertTrue(potato_res["suitability_score"] > wheat_res["suitability_score"])
        self.assertIn("ideal range", potato_res["ph_note"])
        self.assertIn("Acidic soil gap", wheat_res["ph_note"])

    def test_dynamic_response_to_alkaline_soil(self):
        """
        Validates that entered alkaline pH 8.0 dynamically boosts Sorghum/Cotton
        and penalizes Potato (which risks scab at pH > 6.5).
        """
        results = self.engine.evaluate_all_crops(
            soil_ph=8.0,
            soil_n=60.0,
            soil_p=30.0,
            soil_k=30.0,
            season="kharif",
            temperature_c=28.0,
            water_access_mm=600.0
        )

        sorghum_res = next((r for r in results if r["crop_id"] == "sorghum"), None)
        potato_res = next((r for r in results if r["crop_id"] == "potato"), None)

        self.assertIsNotNone(sorghum_res)
        self.assertIsNotNone(potato_res)
        self.assertTrue(sorghum_res["suitability_score"] > potato_res["suitability_score"])
        self.assertEqual(sorghum_res["ph_score"], 100.0)

    def test_dynamic_response_to_temperature_and_season(self):
        """
        Validates that 16°C in Rabi dynamically ranks Wheat/Mustard on top
        while Cotton/Sugarcane score low due to heat requirements.
        """
        results = self.engine.evaluate_all_crops(
            soil_ph=6.8,
            soil_n=100.0,
            soil_p=40.0,
            soil_k=40.0,
            season="rabi",
            temperature_c=16.0,
            water_access_mm=500.0
        )

        wheat_res = next((r for r in results if r["crop_id"] == "wheat"), None)
        cotton_res = next((r for r in results if r["crop_id"] == "cotton"), None)

        self.assertIsNotNone(wheat_res)
        self.assertIsNotNone(cotton_res)
        self.assertTrue(wheat_res["suitability_score"] > 85.0)
        self.assertTrue(cotton_res["suitability_score"] < 50.0)

if __name__ == "__main__":
    unittest.main()
