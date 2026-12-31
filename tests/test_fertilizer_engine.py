import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from fertilizer_engine import FertilizerEngine
from unit_engine import convert_to_hectares

class TestFertilizerEngine(unittest.TestCase):
    def setUp(self):
        self.engine = FertilizerEngine()

    def test_worked_wheat_test_case(self):
        """
        Worked test case from spec:
        wheat, requirement 120 kg N/ha, soil supply 40, deficit 80, urea at 46%,
        gives about 174 kg urea per ha, so about 141 kg for 0.81 ha (2 acres).
        The test must reproduce this.
        """
        req_n = 120.0
        soil_n = 40.0
        # 2 acres in ha:
        area_ha_2acres = convert_to_hectares(2.0, "acre") # 0.8094 ha, rounded to 0.81 ha

        # Run direct single-nutrient urea calculation
        result = self.engine.calculate_single_nutrient_urea(req_n, soil_n, area_ha_2acres)
        
        self.assertEqual(result["deficit_n_kg_ha"], 80.0)
        
        # 80 / 0.46 = 173.913 kg/ha -> approx 174 kg
        self.assertAlmostEqual(result["urea_per_ha_kg"], 173.913, places=2)
        
        # For 0.81 ha (2 acres): 173.913 * 0.8094 = 140.76 kg -> approx 141 kg
        self.assertAlmostEqual(result["total_urea_kg"], 140.76, places=1)
        self.assertTrue(140.0 <= result["total_urea_kg"] <= 141.5)

    def test_balanced_plan_with_dap_nitrogen_credit(self):
        """
        When DAP is used for P2O5, the nitrogen it supplies must be subtracted from urea.
        """
        soil_test = {"n_kg_ha": 40.0, "p_kg_ha": 20.0, "k_kg_ha": 30.0}
        area_ha = convert_to_hectares(2.0, "acre") # ~0.8094 ha

        plan = self.engine.calculate_balanced_fertilizer_plan("wheat", soil_test, area_ha)

        # Wheat P2O5 requirement is 60, soil is 20 -> deficit 40 kg/ha
        # DAP per ha = 40 / 0.46 = 86.96 kg/ha
        self.assertAlmostEqual(plan["per_ha_kg"]["dap"], 86.96, places=1)

        # N supplied by DAP = 86.96 * 0.18 = 15.65 kg N
        # Net N deficit = 80 - 15.65 = 64.35 kg N
        # Adjusted Urea per ha = 64.35 / 0.46 = 139.89 kg/ha
        self.assertAlmostEqual(plan["per_ha_kg"]["urea"], 139.89, places=1)

        # Confirm DAP supplies basal P and MOP supplies basal K
        self.assertIn("basal", plan["splits"])
        self.assertIn("first_top_dress", plan["splits"])
        self.assertIn("second_top_dress", plan["splits"])

    def test_negative_or_zero_deficit_recommends_zero(self):
        """
        If soil supply exceeds crop requirement, deficit is zero and no fertilizer is recommended.
        """
        soil_rich = {"n_kg_ha": 150.0, "p_kg_ha": 100.0, "k_kg_ha": 100.0}
        plan = self.engine.calculate_balanced_fertilizer_plan("wheat", soil_rich, 1.0)
        self.assertEqual(plan["total_scaled_kg"]["urea"], 0.0)
        self.assertEqual(plan["total_scaled_kg"]["dap"], 0.0)
        self.assertEqual(plan["total_scaled_kg"]["mop"], 0.0)

if __name__ == "__main__":
    unittest.main()
