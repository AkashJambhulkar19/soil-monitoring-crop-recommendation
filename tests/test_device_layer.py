import unittest
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from device_simulator import FieldNodeSimulator

class TestDeviceLayer(unittest.TestCase):
    def setUp(self):
        self.node = FieldNodeSimulator(
            node_id="TEST_NODE_01",
            moisture_threshold_pct=35.0,
            max_run_time_sec=10,
            cooldown_sec=5
        )

    def test_telemetry_schema_compliance(self):
        """
        Validates telemetry JSON against the strict specification in F9.
        """
        payload = self.node.generate_telemetry_payload()

        self.assertIn("ts", payload)
        self.assertIn("sensors", payload)
        self.assertIn("pump", payload)

        sensors = payload["sensors"]
        self.assertIn("soil_moisture_pct", sensors)
        self.assertIn("soil_temp_c", sensors)
        self.assertIn("air_temp_c", sensors)
        self.assertIn("humidity_pct", sensors)

        pump = payload["pump"]
        self.assertIn("state", pump)
        self.assertIn("last_run_s", pump)
        self.assertIn(pump["state"], ["on", "off"])

    def test_status_heartbeat_schema(self):
        """
        Validates node status heartbeat structure.
        """
        status = self.node.generate_status_payload()
        self.assertEqual(status["node_id"], "TEST_NODE_01")
        self.assertTrue(status["online"])
        self.assertIn("last_seen", status)
        self.assertIn("battery_pct", status)

    def test_command_reception(self):
        """
        Tests processing incoming commands from Firebase RTDB.
        """
        self.node.process_incoming_command({"action": "pump_on"})
        self.assertEqual(self.node.pump_state, "on")

        self.node.process_incoming_command({"action": "pump_off"})
        self.assertEqual(self.node.pump_state, "off")

    def test_autonomous_irrigation_loop_without_cloud(self):
        """
        Validates that the node autonomously triggers irrigation when moisture falls below threshold.
        """
        # Force moisture below threshold
        self.node.soil_moisture_pct = 32.0 # Threshold is 35%
        self.node.step_physics(delta_seconds=5.0)

        # Autonomous loop should turn pump ON
        self.assertEqual(self.node.pump_state, "on")

    def test_safety_cooldown_enforcement(self):
        """
        Validates that cooldown safety prevents rapid restart.
        """
        # Start and stop pump
        self.node.set_pump("on")
        self.node.set_pump("off")

        # Immediate restart attempt must be rejected by cooldown safety
        restart_success = self.node.set_pump("on")
        self.assertFalse(restart_success)
        self.assertEqual(self.node.pump_state, "off")

if __name__ == "__main__":
    unittest.main()
