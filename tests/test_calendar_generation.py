import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from crop_calendar_generator import CropCalendarGenerator
from calendar_engine import process_calendar_weather_adjustments
from fertilizer_engine import FertilizerEngine
from farmer_log_engine import FarmerLogEngine
from unit_engine import convert_to_hectares

class TestCalendarGeneration(unittest.TestCase):
    def setUp(self):
        self.cal_gen = CropCalendarGenerator()
        self.fert_engine = FertilizerEngine()

    def test_full_season_calendar_generation_for_wheat(self):
        """
        Validates generation of full season task timeline for 2 acres of Wheat.
        """
        area_ha = convert_to_hectares(2.0, "acre") # ~0.8094 ha
        soil = {"n_kg_ha": 40.0, "p_kg_ha": 20.0, "k_kg_ha": 30.0}
        fert_plan = self.fert_engine.calculate_balanced_fertilizer_plan("wheat", soil, area_ha)

        tasks = self.cal_gen.generate_season_calendar(
            crop_id="wheat",
            sowing_date_str="2026-11-01",
            area_ha=area_ha,
            fertilizer_plan=fert_plan
        )

        task_types = [t["type"] for t in tasks]
        self.assertIn("land_prep", task_types)
        self.assertIn("fertilizer", task_types)
        self.assertIn("irrigation", task_types)
        self.assertIn("weeding", task_types)
        self.assertIn("harvest", task_types)

        # Check sowing date is Day 0 (2026-11-01)
        sowing_task = next(t for t in tasks if t["id"] == "wheat_sowing_basal")
        self.assertEqual(sowing_task["dueDate"], "2026-11-01")

        # Check CRI irrigation is at Day 16 (2026-11-17)
        cri_task = next(t for t in tasks if "cri" in t["id"])
        self.assertEqual(cri_task["dueDate"], "2026-11-17")

        # Check harvest task (130 days after Nov 1, 2026 is March 11, 2027)
        harvest_task = next(t for t in tasks if t["id"] == "wheat_harvest")
        self.assertEqual(harvest_task["dueDate"], "2027-03-11")

    def test_weather_adjustments_heat_wave_and_humidity_alerts(self):
        """
        Validates that prolonged high humidity creates disease scouting alert,
        and severe heat wave creates heat protection task.
        """
        area_ha = 1.0
        fert_plan = self.fert_engine.calculate_balanced_fertilizer_plan("wheat", {"n_kg_ha": 40}, area_ha)
        tasks = self.cal_gen.generate_season_calendar("wheat", "2026-11-01", area_ha, fert_plan)

        # 5-day forecast with consecutive high humidity (90%) and rain on Day 16 (CRI irrigation day)
        forecast = [
            {"date": "2026-11-16", "rain_sum_mm": 0.0, "humidity_mean_pct": 90.0, "temp_max_c": 24.0},
            {"date": "2026-11-17", "rain_sum_mm": 22.0, "humidity_mean_pct": 92.0, "temp_max_c": 24.0}, # Rain moves CRI irrigation!
            {"date": "2026-11-18", "rain_sum_mm": 5.0, "humidity_mean_pct": 88.0, "temp_max_c": 25.0},
            {"date": "2026-11-19", "rain_sum_mm": 0.0, "humidity_mean_pct": 80.0, "temp_max_c": 39.0}, # Heat wave day 1
            {"date": "2026-11-20", "rain_sum_mm": 0.0, "humidity_mean_pct": 75.0, "temp_max_c": 39.5}, # Heat wave day 2
        ]

        result = process_calendar_weather_adjustments(tasks, forecast)
        updated_tasks = result["tasks"]
        change_log = result["change_log"]

        # 1. Rain postponed the CRI irrigation
        self.assertTrue(len(change_log) > 0)
        self.assertTrue(any("22.0 mm rain forecast" in entry["reason"] for entry in change_log))

        # 2. Disease scouting alert task was created due to humidity >= 85%
        has_disease_alert = any("Disease Risk Alert" in t["title"] for t in updated_tasks)
        self.assertTrue(has_disease_alert)

        # 3. Heat wave protective task was created due to temp >= 38C
        has_heat_alert = any("Heat Stress Warning" in t["title"] for t in updated_tasks)
        self.assertTrue(has_heat_alert)

    def test_farmer_activity_log_and_harvest_yield(self):
        """
        Validates logging of irrigation, fertilizers, observations, and harvest yield.
        """
        log_engine = FarmerLogEngine(plot_id="plot_01", season_id="season_wheat_2026")

        log_engine.log_irrigation(duration_mins=45, water_liters=540.0, notes="CRI irrigation")
        log_engine.log_fertilizer(fertilizer_name="Urea", quantity_kg=35.0, stage="CRI")
        log_engine.log_observation(note="Roots healthy, no rust spots observed")
        log_engine.log_harvest_yield(yield_quintals=40.0, area_ha=0.81)

        summary = log_engine.get_season_summary()
        self.assertEqual(summary["total_events"], 4)
        self.assertEqual(summary["total_water_consumed_liters"], 540.0)
        self.assertEqual(summary["total_fertilizer_applied_kg"], 35.0)
        self.assertEqual(summary["harvest_yield_quintals"], 40.0)
        # Yield per ha: 40 / 0.81 = ~49.38 quintals/ha
        harvest_entry = summary["entries"][-1]
        self.assertAlmostEqual(harvest_entry["yield_quintals_per_ha"], 49.38, places=1)

if __name__ == "__main__":
    unittest.main()
