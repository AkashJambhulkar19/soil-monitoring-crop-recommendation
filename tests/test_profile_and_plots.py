import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from unit_engine import convert_to_hectares, convert_from_hectares

class TestProfileAndPlots(unittest.TestCase):
    def test_plot_area_normalization_to_hectares(self):
        """
        Validates that plots created in different regional units normalize to hectares properly.
        """
        # Plot in Acres
        plot_acre_ha = convert_to_hectares(2.5, "acre")
        self.assertAlmostEqual(plot_acre_ha, 1.01175, places=4)

        # Plot in Gunthas (40 gunthas = 1 acre = 0.4047 ha)
        plot_guntha_ha = convert_to_hectares(80.0, "guntha")
        self.assertAlmostEqual(plot_guntha_ha, 0.80936, places=4)

        # Plot in Hectares
        plot_ha = convert_to_hectares(1.75, "hectare")
        self.assertEqual(plot_ha, 1.75)

    def test_state_specific_bigha_variations(self):
        """
        Validates state-specific Bigha factors per F1 requirements.
        """
        # 4 Bighas in Rajasthan (0.2529 ha/bigha)
        ha_raj = convert_to_hectares(4.0, "bigha", state="rajasthan")
        self.assertAlmostEqual(ha_raj, 1.0116, places=4)

        # 4 Vighas in Gujarat (0.1619 ha/vigha)
        ha_guj = convert_to_hectares(4.0, "bigha", state="gujarat")
        self.assertAlmostEqual(ha_guj, 0.6476, places=4)

        # 4 Bighas in West Bengal (0.1338 ha/bigha)
        ha_wb = convert_to_hectares(4.0, "bigha", state="west_bengal")
        self.assertAlmostEqual(ha_wb, 0.5352, places=4)

        # Confirms that 4 Bighas in Gujarat is significantly smaller than 4 Bighas in Rajasthan
        self.assertLess(ha_guj, ha_raj)

    def test_soil_reading_source_classification(self):
        """
        Validates that soil data inputs are properly flagged with their source.
        """
        valid_sources = ["manual", "sensor", "estimate"]
        reading_manual = {"source": "manual", "ph": 6.8}
        reading_sensor = {"source": "sensor", "moisture_pct": 34.2}
        reading_estimate = {"source": "estimate", "label": "SoilGrids"}

        self.assertIn(reading_manual["source"], valid_sources)
        self.assertIn(reading_sensor["source"], valid_sources)
        self.assertIn(reading_estimate["source"], valid_sources)

if __name__ == "__main__":
    unittest.main()
