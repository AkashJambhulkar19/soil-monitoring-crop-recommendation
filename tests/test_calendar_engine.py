import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from calendar_engine import evaluate_task_rescheduling

class TestCalendarRescheduling(unittest.TestCase):
    def test_rain_forecast_postpones_irrigation_with_reason(self):
        """
        Acceptance Check:
        A forecast of heavy rain moves a scheduled irrigation and shows the reason in the calendar.
        """
        task = {
            "id": "task_irrig_01",
            "type": "irrigation",
            "dueDate": "2026-11-25", # Wednesday
            "status": "pending",
            "title": "CRI Stage Irrigation"
        }

        # 20 mm rain forecast on Wednesday (exceeds default 10 mm threshold)
        forecast = [
            {"date": "2026-11-25", "rain_sum_mm": 20.0, "temp_max_c": 28.0, "wind_max_kmh": 12.0}
        ]

        result = evaluate_task_rescheduling(task, forecast)
        self.assertTrue(result["has_changed"])
        updated = result["updated_task"]
        self.assertEqual(updated["dueDate"], "2026-11-27") # Moved to Friday (+2 days)
        self.assertEqual(updated["changedFrom"], "2026-11-25")
        self.assertIn("20.0 mm rain forecast", updated["changeReason"])

    def test_no_rain_leaves_irrigation_unchanged(self):
        task = {
            "id": "task_irrig_02",
            "type": "irrigation",
            "dueDate": "2026-11-25",
            "status": "pending",
            "title": "CRI Stage Irrigation"
        }
        forecast = [
            {"date": "2026-11-25", "rain_sum_mm": 2.0, "temp_max_c": 26.0, "wind_max_kmh": 8.0}
        ]
        result = evaluate_task_rescheduling(task, forecast)
        self.assertFalse(result["has_changed"])
        self.assertEqual(result["updated_task"]["dueDate"], "2026-11-25")

    def test_soil_moisture_adequacy_defers_irrigation(self):
        task = {
            "id": "task_irrig_03",
            "type": "irrigation",
            "dueDate": "2026-11-25",
            "status": "pending",
            "title": "Routine Irrigation"
        }
        forecast = [{"date": "2026-11-25", "rain_sum_mm": 0.0}]
        # Telemetry reports 46% moisture (exceeds 35% + 8% threshold)
        telemetry = {"soil_moisture_pct": 46.0}

        result = evaluate_task_rescheduling(task, forecast, telemetry=telemetry, moisture_threshold_pct=35.0)
        self.assertTrue(result["has_changed"])
        self.assertIn("soil moisture is adequate", result["updated_task"]["changeReason"])

    def test_spraying_deferred_under_high_wind_or_rain(self):
        task = {
            "id": "task_spray_01",
            "type": "spraying",
            "dueDate": "2026-11-25",
            "status": "pending",
            "title": "Foliar Micronutrient Spray"
        }
        forecast = [
            {"date": "2026-11-25", "rain_sum_mm": 0.0, "wind_max_kmh": 28.0} # High wind
        ]
        result = evaluate_task_rescheduling(task, forecast)
        self.assertTrue(result["has_changed"])
        self.assertIn("wind", result["updated_task"]["changeReason"])

if __name__ == "__main__":
    unittest.main()
