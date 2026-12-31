import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.moisture_engine import MoistureEngine
from tools.unit_engine import convert_from_hectares, convert_to_hectares

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


class TestMaharashtraRegion(unittest.TestCase):
    def test_maharashtra_in_units_json_and_guntha_standard(self):
        with open(os.path.join(DATA_DIR, "units.json"), "r", encoding="utf-8") as f:
            units = json.load(f)
        self.assertIn("maharashtra", units["bigha_by_state"])
        mh = units["bigha_by_state"]["maharashtra"]
        self.assertIn("Maharashtra", mh["state_name"])
        self.assertIn("7/12", mh["note"])

        # 40 Gunthas = 1 Acre in Maharashtra
        ha_40g = convert_to_hectares(40.0, "guntha", "maharashtra")
        self.assertAlmostEqual(ha_40g, 0.40468, places=4)
        back_gunthas = convert_from_hectares(0.4047, "guntha", "maharashtra")
        self.assertAlmostEqual(back_gunthas, 40.0, places=1)

    def test_all_five_maharashtra_regions_valid(self):
        with open(os.path.join(DATA_DIR, "maharashtra_regions.json"), "r", encoding="utf-8") as f:
            mh_data = json.load(f)
        with open(os.path.join(DATA_DIR, "crops.json"), "r", encoding="utf-8") as f:
            crop_ids = {c["id"] for c in json.load(f)["crops"]}

        self.assertIn("Advisory only", mh_data["_disclaimer"])
        regions = mh_data["regions"]
        expected = {"north_maharashtra", "western_maharashtra", "vidarbha", "marathwada", "konkan"}
        self.assertEqual(set(regions.keys()), expected)

        m_engine = MoistureEngine()
        for rkey, info in regions.items():
            self.assertFalse(info["verified"], f"{rkey} must be marked verified: false")
            self.assertTrue(len(info["districts"]) > 0)
            self.assertIn(info["default_soil_texture"], m_engine.textures)
            self.assertEqual(len(info["typical_ph"]), 2)
            self.assertLess(info["typical_ph"][0], info["typical_ph"][1])
            for cid in info["key_crop_ids"]:
                self.assertIn(cid, crop_ids, f"Unknown crop_id {cid} in {rkey}")


if __name__ == "__main__":
    unittest.main()
