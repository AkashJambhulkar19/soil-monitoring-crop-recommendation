import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from irrigation_controller import IrrigationController

class TestIrrigationControl(unittest.TestCase):
    def setUp(self):
        self.controller = IrrigationController(
            node_id="TEST_NODE_IRRIG",
            moisture_threshold_pct=35.0,
            max_run_time_sec=1800, # 30 minutes
            cooldown_sec=900       # 15 minutes
        )

    def test_acceptance_check_max_runtime_safety_cutoff(self):
        """
        Acceptance Check from Spec:
        Pump safety limits stop a run that exceeds the maximum time (1800 seconds / 30 mins).
        """
        start_time = 1000000.0
        res = self.controller.start_pump("manual", "Farmer started pump", now=start_time)
        self.assertTrue(res["success"])
        self.assertEqual(self.controller.pump_state, "on")

        # After 1799 seconds: still running within safe limit
        safe_check = self.controller.check_safety_limits(now=start_time + 1799.0)
        self.assertIsNone(safe_check)
        self.assertEqual(self.controller.pump_state, "on")

        # After 1801 seconds: Exceeds 1800s safety limit -> Must stop pump!
        safety_stop = self.controller.check_safety_limits(now=start_time + 1801.0)
        self.assertIsNotNone(safety_stop)
        self.assertEqual(self.controller.pump_state, "off")
        self.assertIn("SAFETY_LIMIT_MAX_RUNTIME_EXCEEDED", safety_stop["reason"])

    def test_cooldown_safety_enforcement(self):
        """
        Ensures pump cannot be restarted before the 15-minute cooldown period expires.
        """
        t0 = 1000000.0
        self.controller.start_pump("manual", "Cycle 1", now=t0)
        self.controller.stop_pump("Normal stop", now=t0 + 600.0)

        # 5 minutes later (300s): cooldown is still active (needs 900s)
        restart_attempt = self.controller.start_pump("manual", "Immediate restart", now=t0 + 900.0)
        self.assertFalse(restart_attempt["success"])
        self.assertIn("Cooldown active", restart_attempt["message"])

        # 16 minutes later (960s after stop): cooldown expired -> restart succeeds
        valid_restart = self.controller.start_pump("manual", "Valid restart", now=t0 + 600.0 + 960.0)
        self.assertTrue(valid_restart["success"])

    def test_rain_skip_rule_in_automatic_mode(self):
        """
        When moisture is low but rain forecast >= 10mm, automatic irrigation is skipped.
        """
        # Low moisture (30% vs threshold 35%), but 15mm rain forecast in next 24h
        res = self.controller.evaluate_automatic_irrigation(
            current_moisture=30.0,
            rain_forecast_next_24h_mm=15.0,
            rain_skip_threshold_mm=10.0,
            now=1000000.0
        )
        self.assertIsNotNone(res)
        self.assertTrue(res.get("skipped", False))
        self.assertIn("rain forecast", res["reason"])
        self.assertEqual(self.controller.pump_state, "off")

    def test_dry_run_protection_stops_pump(self):
        """
        If pump runs for >= 30 seconds with 0 flow sensor pulses, trips dry-run safety.
        """
        t0 = 1000000.0
        self.controller.start_pump("manual", "Starting pump with empty pipe", now=t0)
        self.controller.flow_sensor_present = True

        # Check at 35 seconds with 0 pulses detected
        dry_run_result = self.controller.check_dry_run_protection(
            elapsed_sec=35.0, pulses_detected=0, now=t0 + 35.0
        )
        self.assertIsNotNone(dry_run_result)
        self.assertEqual(self.controller.pump_state, "off")
        self.assertIn("SAFETY_DRY_RUN", dry_run_result["reason"])

    def test_water_volume_logging(self):
        """
        Validates water volume accounting from flow sensor pulses.
        450 pulses = 1 Liter.
        """
        t0 = 1000000.0
        self.controller.start_pump("manual", "Filling field", now=t0)
        self.controller.flow_pulses = 4500 # 10 Liters
        stop_res = self.controller.stop_pump("Finished", now=t0 + 120.0)

        self.assertEqual(stop_res["water_used_liters"], 10.0)
        self.assertEqual(self.controller.total_water_liters, 10.0)

if __name__ == "__main__":
    unittest.main()
