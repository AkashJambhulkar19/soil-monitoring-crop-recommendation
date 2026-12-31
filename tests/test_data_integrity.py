import json
import os
import unittest

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class TestDataIntegrity(unittest.TestCase):
    def test_units_json_exists_and_valid(self):
        filepath = os.path.join(DATA_DIR, "units.json")
        self.assertTrue(os.path.exists(filepath), "data/units.json must exist")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.assertIn("standard_units", data)
        self.assertIn("bigha_by_state", data)
        
        # Verify acre and guntha conversion factors
        self.assertAlmostEqual(data["standard_units"]["acre"]["factor_to_ha"], 0.4047, places=4)
        self.assertAlmostEqual(data["standard_units"]["guntha"]["factor_to_ha"], 0.010117, places=6)
        self.assertEqual(data["standard_units"]["hectare"]["factor_to_ha"], 1.0)
        
        # Verify state bighas
        bigha_states = data["bigha_by_state"]
        self.assertIn("rajasthan", bigha_states)
        self.assertIn("uttar_pradesh_west", bigha_states)
        self.assertIn("gujarat", bigha_states)
        self.assertIn("west_bengal", bigha_states)

    def test_fertilizers_json_disclaimer_and_verification_flags(self):
        filepath = os.path.join(DATA_DIR, "fertilizers.json")
        self.assertTrue(os.path.exists(filepath), "data/fertilizers.json must exist")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        self.assertIn("_disclaimer", data)
        self.assertIn("Advisory only", data["_disclaimer"])
        
        fertilizers = {item["id"]: item for item in data["fertilizers"]}
        for fid in ["urea", "dap", "ssp", "mop"]:
            self.assertIn(fid, fertilizers)
            self.assertFalse(fertilizers[fid]["verified"], f"{fid} must be marked verified: false")
            self.assertTrue(len(fertilizers[fid]["source"]) > 0, f"{fid} must have source")

        # Nutrient fractions validation
        self.assertEqual(fertilizers["urea"]["nutrient_fractions"]["N"], 0.46)
        self.assertEqual(fertilizers["dap"]["nutrient_fractions"]["P2O5"], 0.46)
        self.assertEqual(fertilizers["dap"]["nutrient_fractions"]["N"], 0.18)
        self.assertEqual(fertilizers["mop"]["nutrient_fractions"]["K2O"], 0.60)
        
        # Soil amendments: Verify Gypsum rule
        amendments = {item["id"]: item for item in data["soil_amendments"]}
        self.assertIn("gypsum", amendments)
        self.assertEqual(amendments["gypsum"]["target_condition"], "sodic_soil")
        self.assertIn("sodic", amendments["gypsum"]["important_rule"].lower())

    def test_crops_json_has_six_crops_unverified(self):
        filepath = os.path.join(DATA_DIR, "crops.json")
        self.assertTrue(os.path.exists(filepath), "data/crops.json must exist")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        self.assertIn("_disclaimer", data)
        crop_ids = {c["id"]: c for c in data["crops"]}
        required_crops = ["wheat", "rice", "maize", "tomato", "potato", "soybean"]
        
        for cid in required_crops:
            self.assertIn(cid, crop_ids, f"Crop {cid} missing from crops.json")
            c = crop_ids[cid]
            self.assertFalse(c["verified"], f"Crop {cid} must have verified: false")
            self.assertTrue(len(c["source"]) > 0, f"Crop {cid} must have explicit source")
            self.assertIn("optimum_ranges", c)
            self.assertIn("standard_rdf_kg_ha", c)
            self.assertIn("stages", c)

    def test_diseases_json_crop_support_metadata(self):
        filepath = os.path.join(DATA_DIR, "diseases.json")
        self.assertTrue(os.path.exists(filepath), "data/diseases.json must exist")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        self.assertIn("supported_crop_ids", data)
        self.assertIn("unsupported_crop_ids", data)
        # Wheat and Rice must be flagged as unsupported by PlantVillage
        self.assertIn("wheat", data["unsupported_crop_ids"])
        self.assertIn("rice", data["unsupported_crop_ids"])
        self.assertIn("tomato", data["supported_crop_ids"])
        
        for d in data["diseases"]:
            self.assertFalse(d["verified"])
            self.assertTrue(len(d["source"]) > 0)
            self.assertTrue(len(d["organic_treatment"]) > 0)
            self.assertTrue(len(d["chemical_treatment"]) > 0)

if __name__ == "__main__":
    unittest.main()
