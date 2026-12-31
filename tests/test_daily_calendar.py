import unittest
import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from daily_calendar_engine import DailyCalendarEngine

class TestDailyCalendarEngine(unittest.TestCase):
    def setUp(self):
        self.engine = DailyCalendarEngine()

    def test_daily_schedule_generation_wheat(self):
        """
        Validates generation of daily calendar tasks and categorization for Wheat.
        """
        sowing_date = "2026-11-01"
        simulated_today = "2026-11-21" # Day 20 (CRI stage approaching)
        
        schedule = self.engine.generate_daily_schedule(
            crop_id="wheat",
            sowing_date_str=sowing_date,
            area_ha=0.8094,
            simulated_today_str=simulated_today
        )

        self.assertEqual(schedule["crop_id"], "wheat")
        self.assertEqual(schedule["days_after_sowing"], 20)
        self.assertIn("Crown Root Initiation", schedule["current_stage"])
        
        # Should have land prep and sowing marked completed
        completed_ids = [t["task_id"] for t in schedule["completed_tasks"]]
        self.assertIn("wheat_land_prep", completed_ids)
        self.assertIn("wheat_sowing", completed_ids)

        # Total tasks must cover land prep, sowing, irrigations, top dressing, weeding, harvest
        self.assertTrue(schedule["summary"]["total_tasks"] >= 6)

    def test_multilingual_reminders(self):
        """
        Ensures reminders exist in English, Hindi, and Marathi.
        """
        schedule = self.engine.generate_daily_schedule("wheat", "2026-11-01", 0.8094, "2026-11-01")
        all_tasks = schedule["all_tasks"]
        
        for task in all_tasks:
            self.assertIn("reminders", task)
            self.assertIn("en", task["reminders"])
            self.assertIn("hi", task["reminders"])
            self.assertIn("mr", task["reminders"])
            self.assertTrue(len(task["reminders"]["en"]) > 0)
            self.assertTrue(len(task["reminders"]["hi"]) > 0)
            self.assertTrue(len(task["reminders"]["mr"]) > 0)

    def test_dynamic_weather_reschedule_alert(self):
        """
        Validates that forecast rain >= 10mm postpones irrigation and issues multilingual alert.
        """
        schedule = self.engine.generate_daily_schedule("wheat", "2026-11-01", 0.8094, "2026-11-15")
        
        # Simulate 18mm rain forecast
        res = self.engine.simulate_weather_reschedule(
            schedule=schedule,
            forecast_rain_mm=18.0,
            current_moisture_pct=42.0
        )

        self.assertTrue(res["has_rescheduled"])
        self.assertTrue(res["rescheduled_count"] > 0)
        
        first_event = res["events"][0]
        self.assertIn("Postponed 2 days", first_event["reason"])
        self.assertIn("हवामान अपडेट", first_event["notifications"]["mr"])
        self.assertIn("मौसम अपडेट", first_event["notifications"]["hi"])

if __name__ == "__main__":
    unittest.main()
