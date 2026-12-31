import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.crop_recommendation_engine import CropRecommendationEngine
from tools.daily_calendar_engine import DailyCalendarEngine
from tools.disease_diagnostic_engine import DiseaseDiagnosticEngine
from tools.moisture_engine import MoistureEngine


class TestBugfixes(unittest.TestCase):
    def test_crop_category_filter_vegetables_fruits_commercial(self):
        engine = CropRecommendationEngine()
        all_crops = engine.evaluate_all_crops(6.5, 90, 40, 50, "All Seasons", 25.0, 650.0, "All Categories")
        veg_crops = engine.evaluate_all_crops(6.5, 90, 40, 50, "All Seasons", 25.0, 650.0, "Vegetables")
        fruit_crops = engine.evaluate_all_crops(6.5, 90, 40, 50, "All Seasons", 25.0, 650.0, "Fruits & Spices")
        comm_crops = engine.evaluate_all_crops(6.5, 90, 40, 50, "All Seasons", 25.0, 650.0, "Commercial & Fibre")

        self.assertEqual(len(all_crops), 30)
        self.assertTrue(0 < len(veg_crops) < 30)
        self.assertTrue(0 < len(fruit_crops) < 30)
        self.assertEqual({c["crop_id"] for c in comm_crops}, {"cotton", "sugarcane"})
        self.assertTrue(all("vegetable" in c["crop_group"].lower() for c in veg_crops))
        self.assertTrue(all("fruit" in c["crop_group"].lower() or "spice" in c["crop_group"].lower() for c in fruit_crops))

    def test_season_aliases_zaid_summer_and_late_kharif(self):
        engine = CropRecommendationEngine()
        zaid_res = engine.evaluate_all_crops(6.5, 60, 30, 30, "Zaid (Summer)", 30.0, 450.0)
        pearl = next(r for r in zaid_res if r["crop_id"] == "pearl_millet")
        self.assertEqual(pearl["season_score"], 100.0)

        kharif_res = engine.evaluate_all_crops(6.5, 90, 40, 50, "Kharif (Monsoon)", 24.0, 500.0)
        onion = next(r for r in kharif_res if r["crop_id"] == "onion")
        self.assertEqual(onion["season_score"], 100.0)

    def test_npk_values_affect_crop_scores(self):
        engine = CropRecommendationEngine()
        low_npk = engine.evaluate_all_crops(6.5, 10.0, 5.0, 10.0, "rabi", 20.0, 600.0)
        opt_npk = engine.evaluate_all_crops(6.5, 120.0, 50.0, 45.0, "rabi", 20.0, 600.0)

        wheat_low = next(r for r in low_npk if r["crop_id"] == "wheat")
        wheat_opt = next(r for r in opt_npk if r["crop_id"] == "wheat")
        self.assertGreater(wheat_opt["suitability_score"], wheat_low["suitability_score"])
        self.assertGreater(wheat_opt["npk_score"], wheat_low["npk_score"])
        self.assertIn("npk_note", wheat_opt)

    def test_moisture_engine_supports_bigha_unit(self):
        # Gujarat: 1 Bigha = 0.1619 ha -> 10 mm * 1 bigha = 16,190 L
        vol = MoistureEngine.depth_to_volume_liters(10.0, 1.0, "bigha", state="gujarat")
        self.assertAlmostEqual(vol["area_ha"], 0.1619, places=4)
        self.assertAlmostEqual(vol["volume_liters"], 16190.0, places=0)
        with self.assertRaises(ValueError):
            MoistureEngine.depth_to_volume_liters(10.0, 1.0, "invalid_unit")

    def test_daily_calendar_reschedule_does_not_mutate_original(self):
        engine = DailyCalendarEngine()
        sched = engine.generate_daily_schedule("wheat", "2026-11-01", 0.8094, "2026-11-15")
        orig_dates = {t["task_id"]: t["due_date"] for t in sched["all_tasks"]}
        res = engine.simulate_weather_reschedule(sched, forecast_rain_mm=20.0, current_moisture_pct=40.0)
        self.assertTrue(res["has_rescheduled"])
        after_dates = {t["task_id"]: t["due_date"] for t in sched["all_tasks"]}
        self.assertEqual(orig_dates, after_dates)

    def test_daily_calendar_future_sowing_date(self):
        engine = DailyCalendarEngine()
        future_sow = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")
        sched = engine.generate_daily_schedule("wheat", future_sow, 0.8094, date.today().strftime("%Y-%m-%d"))
        self.assertEqual(sched["raw_days_after_sowing"], -10)
        self.assertIn("Sowing in 10 days", sched["current_stage"])

    def test_disease_engine_handles_none_and_unknown_class(self):
        engine = DiseaseDiagnosticEngine()
        res_none = engine.diagnose_crop_leaf("tomato", simulated_class=None, simulated_confidence=0.9)
        self.assertTrue(res_none["suppress_treatments"])
        self.assertEqual(res_none["status"], "LOW_CONFIDENCE")

        res_unknown = engine.diagnose_crop_leaf("maize", simulated_class="Maize___Early_blight", simulated_confidence=0.9)
        self.assertTrue(res_unknown["suppress_treatments"])
        self.assertEqual(res_unknown["status"], "UNRECOGNIZED_CLASS")


if __name__ == "__main__":
    unittest.main()
