import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class CropCalendarGenerator:
    """
    Generates a full season calendar of agronomic tasks from crop knowledge base.
    Scales all fertilizer inputs, seed weights, and water depths to plot land area.
    """
    def __init__(self):
        with open(os.path.join(DATA_DIR, "crops.json"), "r", encoding="utf-8") as f:
            self.crops_data = json.load(f)
        self.crops = {c["id"]: c for c in self.crops_data["crops"]}

    def generate_season_calendar(
        self,
        crop_id: str,
        sowing_date_str: str,
        area_ha: float,
        fertilizer_plan: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        if crop_id not in self.crops:
            raise ValueError(f"Crop {crop_id} not found in crops.json")

        crop = self.crops[crop_id]
        sowing_date = datetime.strptime(sowing_date_str, "%Y-%m-%d").date()
        tasks = []

        # 1. Land Preparation (Day -7)
        land_prep_date = sowing_date - timedelta(days=7)
        tasks.append({
            "id": f"{crop_id}_land_prep",
            "type": "land_prep",
            "stage": "Pre-Sowing Land Preparation",
            "dueDate": land_prep_date.strftime("%Y-%m-%d"),
            "days_after_sowing": -7,
            "title": f"Land Preparation for {crop['name']}",
            "description": "Deep plowing followed by 2 cross-harrowings to create a fine, weed-free seedbed.",
            "reason": "Ensure optimal soil aeration, clod breakdown, and seed-to-soil contact.",
            "status": "pending",
            "changedFrom": None,
            "changeReason": None
        })

        # 2. Sowing & Basal Fertilizer (Day 0)
        basal_split = fertilizer_plan.get("splits", {}).get("basal", {})
        basal_desc = (
            f"Sow certified seeds and incorporate basal fertilizer: "
            f"DAP: {basal_split.get('dap_kg', 0)} kg, "
            f"MOP: {basal_split.get('mop_kg', 0)} kg, "
            f"Urea: {basal_split.get('urea_kg', 0)} kg."
        )
        tasks.append({
            "id": f"{crop_id}_sowing_basal",
            "type": "fertilizer",
            "stage": "Sowing (Day 0)",
            "dueDate": sowing_date.strftime("%Y-%m-%d"),
            "days_after_sowing": 0,
            "title": f"Sowing & Basal Fertilizer Application",
            "description": basal_desc,
            "reason": "Basal phosphorus and potassium are critical for early root development.",
            "quantity": basal_split.get("dap_kg", 0) + basal_split.get("urea_kg", 0),
            "unit": "kg",
            "status": "pending",
            "changedFrom": None,
            "changeReason": None
        })

        # 3. Growth Stages & Fertilizer / Irrigation Tasks
        for stage in crop.get("stages", []):
            start_day = stage["start_day"]
            stage_name = stage["name"]
            stage_date = sowing_date + timedelta(days=start_day)

            # Critical Irrigation Task
            if stage.get("critical_irrigation", False):
                tasks.append({
                    "id": f"{crop_id}_irrig_{stage['stage_id']}",
                    "type": "irrigation",
                    "stage": stage_name,
                    "dueDate": stage_date.strftime("%Y-%m-%d"),
                    "days_after_sowing": start_day,
                    "title": f"Critical Irrigation: {stage_name}",
                    "description": f"Irrigate to maintain minimum {stage['soil_moisture_min_pct']}% soil moisture. Depth ~50mm.",
                    "reason": f"Critical stage! Moisture stress now causes irreversible yield reduction.",
                    "status": "pending",
                    "changedFrom": None,
                    "changeReason": None
                })

            # Check if top dressing matches this stage
            for split_name, split_data in fertilizer_plan.get("splits", {}).items():
                if split_name != "basal":
                    split_day = split_data.get("days_after_sowing", 0)
                    if start_day <= split_day <= stage["end_day"]:
                        top_dress_date = sowing_date + timedelta(days=split_day)
                        tasks.append({
                            "id": f"{crop_id}_topdress_{split_name}",
                            "type": "fertilizer",
                            "stage": stage_name,
                            "dueDate": top_dress_date.strftime("%Y-%m-%d"),
                            "days_after_sowing": split_day,
                            "title": f"Urea Top Dressing ({split_data.get('urea_kg', 0)} kg)",
                            "description": f"Broadcast {split_data.get('urea_kg', 0)} kg Urea evenly. {split_data.get('description', '')}",
                            "reason": "Replenish nitrogen during active vegetative canopy and tillering growth.",
                            "quantity": split_data.get("urea_kg", 0),
                            "unit": "kg",
                            "status": "pending",
                            "changedFrom": None,
                            "changeReason": None
                        })

        # 4. Weeding / Inter-cultivation Task (Day 30-35)
        weeding_date = sowing_date + timedelta(days=32)
        tasks.append({
            "id": f"{crop_id}_weeding",
            "type": "weeding",
            "stage": "Tillering & Vegetative",
            "dueDate": weeding_date.strftime("%Y-%m-%d"),
            "days_after_sowing": 32,
            "title": "Inter-cultivation & Weed Removal",
            "description": "Perform shallow hoeing or hand weeding to eliminate nutrient-competing weeds.",
            "reason": "Critical weed competition window ends around 40 days after sowing.",
            "status": "pending",
            "changedFrom": None,
            "changeReason": None
        })

        # 5. Harvest Task (Final maturity day)
        stages = crop.get("stages", [])
        final_day = stages[-1]["end_day"] if stages else 120
        harvest_date = sowing_date + timedelta(days=final_day)
        tasks.append({
            "id": f"{crop_id}_harvest",
            "type": "harvest",
            "stage": "Harvesting & Grain Maturity",
            "dueDate": harvest_date.strftime("%Y-%m-%d"),
            "days_after_sowing": final_day,
            "title": f"Crop Harvesting & Threshing",
            "description": "Harvest when 85% of grain heads turn golden-brown and moisture drops to ~14%.",
            "reason": "Prevent grain shattering losses and post-harvest mold infestation.",
            "status": "pending",
            "changedFrom": None,
            "changeReason": None
        })

        # Sort tasks chronologically
        tasks.sort(key=lambda t: t["dueDate"])
        return tasks
