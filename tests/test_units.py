import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from unit_engine import convert_to_hectares, convert_from_hectares

class TestUnitConversions(unittest.TestCase):
    def test_acre_to_hectare(self):
        # 1 acre = 0.4047 ha
        ha = convert_to_hectares(1.0, "acre")
        self.assertAlmostEqual(ha, 0.4047, places=4)

        # 2 acres = 0.8094 ha (approx 0.81 ha)
        ha_2ac = convert_to_hectares(2.0, "acre")
        self.assertAlmostEqual(ha_2ac, 0.8094, places=4)

    def test_guntha_to_hectare(self):
        # 1 guntha = 0.010117 ha
        ha = convert_to_hectares(1.0, "guntha")
        self.assertAlmostEqual(ha, 0.010117, places=6)

        # 40 gunthas = 1 acre = ~0.4047 ha
        ha_40g = convert_to_hectares(40.0, "guntha")
        self.assertAlmostEqual(ha_40g, 0.40468, places=4)

    def test_bigha_by_state(self):
        # Rajasthan Bigha: ~0.2529 ha
        ha_raj = convert_to_hectares(1.0, "bigha", state="rajasthan")
        self.assertAlmostEqual(ha_raj, 0.2529, places=4)

        # Gujarat Vigha: ~0.1619 ha
        ha_guj = convert_to_hectares(1.0, "bigha", state="gujarat")
        self.assertAlmostEqual(ha_guj, 0.1619, places=4)

        # West Bengal Bigha: ~0.1338 ha
        ha_wb = convert_to_hectares(1.0, "bigha", state="west_bengal")
        self.assertAlmostEqual(ha_wb, 0.1338, places=4)

    def test_roundtrip_conversion(self):
        original_acres = 3.5
        ha = convert_to_hectares(original_acres, "acre")
        back_to_acres = convert_from_hectares(ha, "acre")
        self.assertAlmostEqual(original_acres, back_to_acres, places=4)

if __name__ == "__main__":
    unittest.main()
