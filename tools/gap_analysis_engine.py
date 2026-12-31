import json
import os
from typing import Dict, Any, List

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class GapAnalysisEngine:
    def __init__(self):
        with open(os.path.join(DATA_DIR, "crops.json"), "r", encoding="utf-8") as f:
            self.crops_data = json.load(f)
        with open(os.path.join(DATA_DIR, "fertilizers.json"), "r", encoding="utf-8") as f:
            self.fert_data = json.load(f)

        self.crops = {c["id"]: c for c in self.crops_data["crops"]}

    def analyze_gaps(
        self,
        crop_id: str,
        soil_test: Dict[str, float],
        climate: Dict[str, float],
        season: str,
        area_ha: float,
        is_sodic: bool = False
    ) -> Dict[str, Any]:
        """
        Performs exhaustive gap analysis against crop optimum thresholds,
        categorizing into Correctable, Partly Correctable, and Not Correctable.
        """
        if crop_id not in self.crops:
            raise ValueError(f"Crop {crop_id} not recognized.")

        crop = self.crops[crop_id]
        optima = crop["optimum_ranges"]

        gaps = []
        corrective_plan = []
        has_uncorrectable_gap = False

        # 1. Soil pH Gap
        actual_ph = soil_test.get("ph", 6.8)
        ph_min, ph_max = optima["ph"]
        if actual_ph < ph_min:
            ph_deficit = ph_min - actual_ph
            lime_kg_ha = ph_deficit * 1000.0 # 1 tonne per pH point
            total_lime = lime_kg_ha * area_ha
            gaps.append({
                "parameter": "Soil pH",
                "actual": actual_ph,
                "optimum": f"{ph_min} - {ph_max}",
                "status": "Acidic Deficit",
                "classification": "correctable",
                "solution": "Apply Agricultural Lime (Calcium Carbonate)"
            })
            corrective_plan.append({
                "input": "Agricultural Lime (CaCO3)",
                "quantity_kg": round(total_lime, 1),
                "timing": "Apply 4 to 6 weeks before sowing and incorporate into moist soil.",
                "reason": f"Elevate soil pH from {actual_ph} to optimum minimum {ph_min}."
            })
        elif actual_ph > ph_max:
            # Check if sodic soil or simple alkaline calcareous soil
            if is_sodic or actual_ph >= 8.5:
                # Sodic soil -> Gypsum
                gypsum_kg_ha = 2500.0
                total_gypsum = gypsum_kg_ha * area_ha
                gaps.append({
                    "parameter": "Soil Sodicity & pH",
                    "actual": actual_ph,
                    "optimum": f"{ph_min} - {ph_max}",
                    "status": "High Sodicity (Alkali Soil)",
                    "classification": "correctable",
                    "solution": "Apply Agricultural Gypsum (strictly for sodic soil) with drainage"
                })
                corrective_plan.append({
                    "input": "Agricultural Gypsum",
                    "quantity_kg": round(total_gypsum, 1),
                    "timing": "Apply 3 to 4 weeks before sowing followed by ponding/leaching.",
                    "reason": "Displace exchangeable sodium on sodic clay particles (Gypsum is strictly for sodic soil)."
                })
            else:
                # High pH without sodicity -> Elemental Sulphur or FYM
                sulphur_kg_ha = 300.0
                total_sulphur = sulphur_kg_ha * area_ha
                gaps.append({
                    "parameter": "Soil pH",
                    "actual": actual_ph,
                    "optimum": f"{ph_min} - {ph_max}",
                    "status": "Alkaline Excess",
                    "classification": "correctable",
                    "solution": "Apply Elemental Sulphur / Acidifying FYM (Never use gypsum as generic pH reducer)"
                })
                corrective_plan.append({
                    "input": "Elemental Sulphur / Farm Yard Manure (FYM)",
                    "quantity_kg": round(total_sulphur, 1),
                    "timing": "Apply 4 weeks prior to planting alongside 5 tonnes/ha FYM.",
                    "reason": f"Gradually neutralize alkaline soil to reach {ph_max} without adding calcium."
                })
        else:
            gaps.append({
                "parameter": "Soil pH",
                "actual": actual_ph,
                "optimum": f"{ph_min} - {ph_max}",
                "status": "Optimal",
                "classification": "optimal",
                "solution": "No pH amendment needed"
            })

        # 2. Organic Carbon Gap
        oc = soil_test.get("organic_carbon_pct", 0.55)
        if oc < 0.50:
            fym_kg = 5000.0 * area_ha
            gaps.append({
                "parameter": "Organic Carbon",
                "actual": f"{oc}%",
                "optimum": "> 0.75%",
                "status": "Low Organic Matter",
                "classification": "correctable",
                "solution": "Incorporate well-decomposed FYM, compost, or green manure"
            })
            corrective_plan.append({
                "input": "Well-decomposed FYM / Vermicompost",
                "quantity_kg": round(fym_kg, 1),
                "timing": "Incorporate during deep summer plowing 3-4 weeks prior to sowing.",
                "reason": "Build microbial biomass and improve moisture retention."
            })

        # 3. Climate Gaps (Temperature & Season) -> NOT CORRECTABLE
        actual_temp = climate.get("temperature_c", 22.0)
        temp_min, temp_max = optima["temperature_c"]
        if actual_temp < (temp_min - 4.0) or actual_temp > (temp_max + 4.0):
            has_uncorrectable_gap = True
            gaps.append({
                "parameter": "Ambient Temperature",
                "actual": f"{actual_temp}°C",
                "optimum": f"{temp_min} - {temp_max}°C",
                "status": "Extreme Temperature Mismatch",
                "classification": "not_correctable",
                "solution": "Shift sowing date to aligned climate window or switch crop."
            })

        # Season alignment -> NOT CORRECTABLE
        crop_seasons = [s.lower() for s in crop.get("season", [])]
        if season.lower() not in crop_seasons and "all_season" not in crop_seasons:
            has_uncorrectable_gap = True
            gaps.append({
                "parameter": "Cultivation Season",
                "actual": season.upper(),
                "optimum": f"{', '.join(crop_seasons).upper()}",
                "status": "Season Incompatible",
                "classification": "not_correctable",
                "solution": f"Crop cannot be sown in {season.upper()}. Shift sowing or return to Mode A."
            })

        # Suggest going back to Mode A if major uncorrectable gap exists
        recommendation_advice = "Field conditions are suitable for corrective implementation."
        if has_uncorrectable_gap:
            recommendation_advice = (
                "CRITICAL WARNING: Significant uncorrectable environmental gaps detected "
                "(temperature / season). We strongly advise returning to Mode A ('What should I grow?') "
                "to select an ecologically suitable crop for this window."
            )

        return {
            "disclaimer": "Advisory only. Confirm with your local KVK / soil testing lab.",
            "crop_id": crop_id,
            "crop_name": crop["name"],
            "area_ha": area_ha,
            "has_uncorrectable_gap": has_uncorrectable_gap,
            "advice": recommendation_advice,
            "gaps": gaps,
            "corrective_plan": corrective_plan
        }
