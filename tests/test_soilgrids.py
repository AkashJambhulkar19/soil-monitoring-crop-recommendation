import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from soilgrids_client import SoilGridsClient

class TestSoilGrids(unittest.TestCase):
    def test_soilgrids_estimate_label_and_disclaimer(self):
        """
        Validates that SoilGrids estimates are strictly labelled as estimates and carry the disclaimer.
        """
        # Pune coordinates
        estimate = SoilGridsClient.fetch_soil_estimate(18.5204, 73.8567)

        self.assertEqual(estimate["source"], "estimate")
        self.assertIn("SoilGrids Regional Estimate", estimate["label"])
        self.assertFalse(estimate["verified"])
        self.assertIn("Advisory only", estimate["note"])

        # Numerical sanity checks
        self.assertTrue(4.5 <= estimate["ph"] <= 9.0)
        self.assertTrue(10.0 <= estimate["n_kg_ha"] <= 200.0)
        self.assertTrue(estimate["organic_carbon_pct"] > 0.0)

if __name__ == "__main__":
    unittest.main()
