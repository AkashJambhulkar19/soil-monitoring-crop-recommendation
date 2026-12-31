import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from moisture_engine import MoistureEngine

class TestMoisturePhysics(unittest.TestCase):
    def setUp(self):
        self.engine = MoistureEngine()

    def test_faw_formula_calculation(self):
        """
        Validates FAW = (VWC - PWP) / (FC - PWP)
        In Loam: FC = 28%, PWP = 14%, AWC = 14%.
        At VWC = 21%: FAW = (21 - 14) / 14 = 7 / 14 = 0.50 (50% available water).
        """
        res = self.engine.calculate_faw(21.0, "loam")
        self.assertTrue(res["valid"])
        self.assertAlmostEqual(res["faw"], 0.50, places=2)
        self.assertEqual(res["faw_percent"], 50.0)
        self.assertEqual(res["urgency"], "OPTIMAL")

    def test_soil_texture_differential_principle(self):
        """
        Core principle test: The SAME 15% VWC is wet in Sand (FC=10%, PWP=5%)
        but severely dry/wilting in Clay (FC=42%, PWP=28%).
        """
        res_sand = self.engine.calculate_faw(15.0, "sand")
        res_clay = self.engine.calculate_faw(15.0, "clay")

        # In Sand: 15% > 10% FC -> Surplus/Saturation
        self.assertEqual(res_sand["urgency"], "SURPLUS")
        
        # In Clay: 15% < 28% PWP -> Permanent Wilting Point / Critical stress
        self.assertEqual(res_clay["urgency"], "CRITICAL")
        self.assertEqual(res_clay["faw"], 0.0)

    def test_water_depth_to_volume_conversions(self):
        """
        Validates:
        1 mm over 1 ha = 10,000 L
        1 mm over 1 acre ≈ 4,047 L
        """
        vol_ha = self.engine.depth_to_volume_liters(1.0, 1.0, "hectare")
        self.assertEqual(vol_ha["volume_liters"], 10000.0)

        vol_acre = self.engine.depth_to_volume_liters(1.0, 1.0, "acre")
        self.assertAlmostEqual(vol_acre["volume_liters"], 4046.9, places=0)

        # 25 mm irrigation over 2 acres: 25 * 2 * 4046.856 ≈ 202,343 Litres
        vol_2acres = self.engine.depth_to_volume_liters(25.0, 2.0, "acre")
        self.assertAlmostEqual(vol_2acres["volume_liters"], 202342.8, places=0)

    def test_sensor_sanity_guardrails(self):
        """
        Implausible sensor values (< 2% or > 60%) must flag sensor uncertainty.
        """
        bad_reading_low = self.engine.calculate_faw(0.5, "loam")
        self.assertFalse(bad_reading_low["valid"])
        self.assertEqual(bad_reading_low["status"], "SENSOR_ERROR")

        bad_reading_high = self.engine.calculate_faw(85.0, "loam")
        self.assertFalse(bad_reading_high["valid"])
        self.assertEqual(bad_reading_high["status"], "SENSOR_ERROR")

if __name__ == "__main__":
    unittest.main()
