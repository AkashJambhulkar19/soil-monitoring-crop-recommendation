import json
import os
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class FertilizerEngine:
    def __init__(self):
        with open(os.path.join(DATA_DIR, "fertilizers.json"), "r", encoding="utf-8") as f:
            self.fert_data = json.load(f)
        with open(os.path.join(DATA_DIR, "crops.json"), "r", encoding="utf-8") as f:
            self.crops_data = json.load(f)

        self.crops = {c["id"]: c for c in self.crops_data["crops"]}
        self.fertilizers = {f["id"]: f for f in self.fert_data["fertilizers"]}
        self.efficiency = self.fert_data["soil_supply_efficiency_factors"]

    def calculate_single_nutrient_urea(self, req_n_kg_ha: float, soil_n_kg_ha: float, area_ha: float) -> Dict[str, float]:
        """
        Pure single-nutrient urea calculation to reproduce the exact worked test case.
        """
        eff = self.efficiency.get("N", 1.0)
        soil_supply = soil_n_kg_ha * eff
        deficit_n = max(0.0, req_n_kg_ha - soil_supply)
        urea_fraction = self.fertilizers["urea"]["nutrient_fractions"]["N"] # 0.46
        
        urea_per_ha = deficit_n / urea_fraction
        total_urea = urea_per_ha * area_ha

        return {
            "req_n_kg_ha": req_n_kg_ha,
            "soil_n_kg_ha": soil_n_kg_ha,
            "deficit_n_kg_ha": deficit_n,
            "urea_per_ha_kg": urea_per_ha,
            "area_ha": area_ha,
            "total_urea_kg": total_urea
        }

    def calculate_balanced_fertilizer_plan(
        self, crop_id: str, soil_test: Dict[str, float], area_ha: float
    ) -> Dict[str, Any]:
        """
        Calculates balanced fertilizer plan (DAP + Urea + MOP) with DAP nitrogen credit.
        """
        if crop_id not in self.crops:
            raise ValueError(f"Crop {crop_id} not found in knowledge base.")

        crop = self.crops[crop_id]
        rdf = crop["standard_rdf_kg_ha"]

        eff_n = self.efficiency.get("N", 1.0)
        eff_p = self.efficiency.get("P", 1.0)
        eff_k = self.efficiency.get("K", 1.0)

        soil_n = soil_test.get("n_kg_ha", 0.0) * eff_n
        soil_p = soil_test.get("p_kg_ha", 0.0) * eff_p
        soil_k = soil_test.get("k_kg_ha", 0.0) * eff_k

        # 1. Deficits
        deficit_n = max(0.0, rdf["n"] - soil_n)
        deficit_p = max(0.0, rdf["p2o5"] - soil_p)
        deficit_k = max(0.0, rdf["k2o"] - soil_k)

        # 2. Phosphorus via DAP (DAP has 46% P2O5 and 18% N)
        dap_frac_p = self.fertilizers["dap"]["nutrient_fractions"]["P2O5"] # 0.46
        dap_frac_n = self.fertilizers["dap"]["nutrient_fractions"]["N"]    # 0.18
        
        dap_per_ha = deficit_p / dap_frac_p if deficit_p > 0 else 0.0
        n_supplied_by_dap = dap_per_ha * dap_frac_n

        # 3. Nitrogen via Urea (subtract N supplied by DAP)
        net_deficit_n = max(0.0, deficit_n - n_supplied_by_dap)
        urea_frac_n = self.fertilizers["urea"]["nutrient_fractions"]["N"]  # 0.46
        urea_per_ha = net_deficit_n / urea_frac_n if net_deficit_n > 0 else 0.0

        # 4. Potash via MOP (60% K2O)
        mop_frac_k = self.fertilizers["mop"]["nutrient_fractions"]["K2O"]  # 0.60
        mop_per_ha = deficit_k / mop_frac_k if deficit_k > 0 else 0.0

        # Total quantities scaled to farm land area
        total_dap_kg = dap_per_ha * area_ha
        total_urea_kg = urea_per_ha * area_ha
        total_mop_kg = mop_per_ha * area_ha

        # Split schedule according to crop definition
        splits = {}
        schedule = crop.get("fertilizer_schedule", {})
        for split_key, split_info in schedule.items():
            n_pct = split_info.get("n_percent", 0.0) / 100.0
            p_pct = split_info.get("p_percent", 0.0) / 100.0
            k_pct = split_info.get("k_percent", 0.0) / 100.0
            
            splits[split_key] = {
                "days_after_sowing": split_info.get("days_after_sowing", 0),
                "urea_kg": round(total_urea_kg * n_pct, 1),
                "dap_kg": round(total_dap_kg * p_pct, 1),
                "mop_kg": round(total_mop_kg * k_pct, 1),
                "description": split_info.get("description", "")
            }

        return {
            "disclaimer": self.fert_data.get("_disclaimer", "Advisory only."),
            "crop_id": crop_id,
            "crop_name": crop["name"],
            "area_ha": area_ha,
            "deficits_kg_ha": {
                "N": deficit_n,
                "P2O5": deficit_p,
                "K2O": deficit_k
            },
            "per_ha_kg": {
                "dap": round(dap_per_ha, 2),
                "urea": round(urea_per_ha, 2),
                "mop": round(mop_per_ha, 2)
            },
            "total_scaled_kg": {
                "dap": round(total_dap_kg, 2),
                "urea": round(total_urea_kg, 2),
                "mop": round(total_mop_kg, 2)
            },
            "bags_estimate": {
                "dap_50kg_bags": round(total_dap_kg / 50.0, 1),
                "urea_45kg_bags": round(total_urea_kg / 45.0, 1),
                "mop_50kg_bags": round(total_mop_kg / 50.0, 1)
            },
            "splits": splits
        }
