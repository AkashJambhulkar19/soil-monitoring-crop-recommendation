import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.crop_recommendation_engine import CropRecommendationEngine
from tools.farm_registry import load_registered_farms, save_registered_farm
from tools.location_analysis_engine import LocationAnalysisEngine
from tools.moisture_engine import MoistureEngine

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


class TestLocationAnalysis(unittest.TestCase):
    def setUp(self):
        self.loc = LocationAnalysisEngine()
        with open(os.path.join(DATA_DIR, "crops.json"), "r", encoding="utf-8") as f:
            self.crop_ids = {c["id"] for c in json.load(f)["crops"]}

    def test_all_34_maharashtra_districts_loaded_and_valid(self):
        self.assertEqual(len(self.loc.districts), 34)
        m_engine = MoistureEngine()
        missing_weather = []
        for name, info in self.loc.districts.items():
            self.assertIn(info["division"], self.loc.regions)
            self.assertTrue(15.0 <= info["lat"] <= 23.0, f"Bad lat for {name}")
            self.assertTrue(72.0 <= info["lon"] <= 81.5, f"Bad lon for {name}")
            self.assertIn(info["soil_texture_key"], m_engine.textures)
            self.assertEqual(len(info["typical_ph"]), 2)
            self.assertLess(info["typical_ph"][0], info["typical_ph"][1])
            self.assertFalse(info["verified"])
            for cid in info["traditional_crops"]:
                self.assertIn(cid, self.crop_ids, f"Unknown crop {cid} in {name}")
            if not info.get("historical_weather"):
                missing_weather.append(name)
        self.assertEqual(missing_weather, [], f"Districts missing weather: {missing_weather}")

    def test_seasonal_comparison_and_location_recommendation(self):
        ctx_ratnagiri = self.loc.build_recommendation_context(
            "Ratnagiri", season="kharif", previous_crop="rice"
        )
        ctx_solapur = self.loc.build_recommendation_context(
            "Solapur", season="rabi", previous_crop="none"
        )
        self.assertIsNotNone(ctx_ratnagiri)
        self.assertIsNotNone(ctx_solapur)

        rec = CropRecommendationEngine()
        rat_res = rec.evaluate_all_crops(5.8, 90, 40, 50, "kharif", 27.0, 1000.0, location_profile=ctx_ratnagiri)
        rice = next(r for r in rat_res if r["crop_id"] == "rice")
        self.assertTrue(rice["is_local_traditional"])
        self.assertIn("Ratnagiri", rice["location_note"])
        self.assertIn("2021–25", rice["weather_comparison_note"])
        self.assertIn("Rotation tip", rice["rotation_note"])

        sol_res = rec.evaluate_all_crops(7.8, 60, 30, 30, "rabi", 25.0, 380.0, location_profile=ctx_solapur)
        jowar = next(r for r in sol_res if r["crop_id"] == "sorghum")
        self.assertTrue(jowar["is_local_traditional"])
        self.assertIn("Solapur", jowar["location_note"])

    def test_compare_with_history_returns_all_insights(self):
        nashik = self.loc.get_district_profile("Nashik")
        insights = self.loc.compare_with_history(nashik, "kharif", 26.0, 7.2, 650.0)
        self.assertEqual(len(insights), 3)
        self.assertTrue(any("Nashik" in s for s in insights))

    def test_farm_registry_save_update_and_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            fpath = os.path.join(tmp, "farms.json")
            p1 = {"name": "Asha Patil", "district": "Nashik", "gat_no": "12/1", "area_acres": 3.0}
            saved1 = save_registered_farm(p1, path=fpath)
            p1_upd = {**saved1, "area_acres": 4.5}
            save_registered_farm(p1_upd, path=fpath)
            farms = load_registered_farms(path=fpath)
            self.assertEqual(len(farms), 1)
            self.assertEqual(farms[0]["area_acres"], 4.5)


if __name__ == "__main__":
    unittest.main()
