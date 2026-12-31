import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from sanity_filter import CropSanityFilter
from gap_analysis_engine import GapAnalysisEngine
from fertilizer_engine import FertilizerEngine
from unit_engine import convert_to_hectares

class TestAdvisoryEngine(unittest.TestCase):
    def setUp(self):
        self.sanity_filter = CropSanityFilter()
        self.gap_engine = GapAnalysisEngine()
        self.fertilizer_engine = FertilizerEngine()

    def test_sanity_filter_rejects_out_of_season_crops(self):
        """
        Validates that Wheat is rejected in Kharif season, but accepted in Rabi.
        """
        # Wheat in Kharif
        is_valid_kharif, reason_kharif = self.sanity_filter.validate_crop_compatibility(
            crop_id="wheat",
            season="kharif",
            temp_c=28.0,
            rainfall_mm=850.0,
            soil_ph=6.8
        )
        self.assertFalse(is_valid_kharif)
        self.assertIn("Not suitable for KHARIF season", reason_kharif)

        # Wheat in Rabi (Optimal)
        is_valid_rabi, reason_rabi = self.sanity_filter.validate_crop_compatibility(
            crop_id="wheat",
            season="rabi",
            temp_c=20.0,
            rainfall_mm=450.0,
            soil_ph=6.8
        )
        self.assertTrue(is_valid_rabi)
        self.assertIn("Optimal", reason_rabi)

    def test_sanity_filter_rejects_extreme_heat(self):
        """
        Validates that temperature above crop tolerance is rejected.
        """
        is_valid, reason = self.sanity_filter.validate_crop_compatibility(
            crop_id="wheat",
            season="rabi",
            temp_c=36.0, # Wheat max is 25°C + 4°C tolerance = 29°C
            rainfall_mm=450.0,
            soil_ph=6.8
        )
        self.assertFalse(is_valid)
        self.assertIn("Temperature too hot", reason)

    def test_gap_analysis_acidic_soil_recommends_lime(self):
        """
        pH < 6.0 must recommend Agricultural Lime scaled to land area.
        """
        soil = {"ph": 5.2, "n_kg_ha": 40.0, "p_kg_ha": 20.0, "k_kg_ha": 30.0}
        climate = {"temperature_c": 20.0}
        area_ha = 1.0 # 1 hectare

        res = self.gap_engine.analyze_gaps("wheat", soil, climate, "rabi", area_ha)
        
        lime_plan = next((p for p in res["corrective_plan"] if "Lime" in p["input"]), None)
        self.assertIsNotNone(lime_plan)
        # Deficit = 6.0 - 5.2 = 0.8 pH points * 1000 kg/ha = 800 kg
        self.assertAlmostEqual(lime_plan["quantity_kg"], 800.0, places=1)
        self.assertIn("before sowing", lime_plan["timing"])

    def test_gap_analysis_gypsum_strictly_for_sodic_soil(self):
        """
        Gypsum must ONLY be recommended for sodic soils, never as generic pH reducer.
        """
        # Sodic soil (ESP > 15% or high sodicity flag)
        soil_sodic = {"ph": 8.8, "n_kg_ha": 40.0}
        res_sodic = self.gap_engine.analyze_gaps("wheat", soil_sodic, {"temperature_c": 20.0}, "rabi", 1.0, is_sodic=True)
        has_gypsum = any("Gypsum" in p["input"] for p in res_sodic["corrective_plan"])
        self.assertTrue(has_gypsum)

        # Alkaline soil without sodicity (e.g. pH 8.0 calcareous soil)
        soil_alkaline = {"ph": 8.0, "n_kg_ha": 40.0}
        res_alkaline = self.gap_engine.analyze_gaps("wheat", soil_alkaline, {"temperature_c": 20.0}, "rabi", 1.0, is_sodic=False)
        has_gypsum_alkaline = any("Gypsum" in p["input"] for p in res_alkaline["corrective_plan"])
        self.assertFalse(has_gypsum_alkaline, "Gypsum must NEVER be recommended for non-sodic alkaline soils")
        
        has_sulphur = any("Sulphur" in p["input"] for p in res_alkaline["corrective_plan"])
        self.assertTrue(has_sulphur)

    def test_gap_analysis_uncorrectable_climate_advises_mode_a(self):
        """
        Uncorrectable season mismatch advises returning to Mode A.
        """
        soil = {"ph": 6.8}
        climate = {"temperature_c": 32.0} # Too hot for Wheat
        res = self.gap_engine.analyze_gaps("wheat", soil, climate, "kharif", 1.0)
        
        self.assertTrue(res["has_uncorrectable_gap"])
        self.assertIn("Mode A", res["advice"])

if __name__ == "__main__":
    unittest.main()
