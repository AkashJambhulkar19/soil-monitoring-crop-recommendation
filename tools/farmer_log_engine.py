import json
from datetime import datetime
from typing import Dict, Any, List, Optional

class FarmerLogEngine:
    """
    Manages in-season farmer field logs:
    - Irrigation applied
    - Fertilizer doses applied
    - Pest / disease scouting observations & leaf photos
    - Harvest yield recorded at end of season
    """
    def __init__(self, plot_id: str, season_id: str):
        self.plot_id = plot_id
        self.season_id = season_id
        self.entries: List[Dict[str, Any]] = []

    def log_irrigation(self, duration_mins: int, water_liters: float, notes: str = "") -> Dict[str, Any]:
        entry = {
            "id": f"log_irrig_{len(self.entries) + 1}",
            "type": "irrigation",
            "timestamp": datetime.now().isoformat(),
            "duration_mins": duration_mins,
            "water_liters": water_liters,
            "notes": notes
        }
        self.entries.append(entry)
        return entry

    def log_fertilizer(self, fertilizer_name: str, quantity_kg: float, stage: str) -> Dict[str, Any]:
        entry = {
            "id": f"log_fert_{len(self.entries) + 1}",
            "type": "fertilizer",
            "timestamp": datetime.now().isoformat(),
            "fertilizer_name": fertilizer_name,
            "quantity_kg": quantity_kg,
            "stage": stage
        }
        self.entries.append(entry)
        return entry

    def log_observation(self, note: str, photo_url: Optional[str] = None) -> Dict[str, Any]:
        entry = {
            "id": f"log_obs_{len(self.entries) + 1}",
            "type": "observation",
            "timestamp": datetime.now().isoformat(),
            "note": note,
            "photo_url": photo_url
        }
        self.entries.append(entry)
        return entry

    def log_harvest_yield(self, yield_quintals: float, area_ha: float) -> Dict[str, Any]:
        yield_per_ha = yield_quintals / area_ha if area_ha > 0 else 0.0
        entry = {
            "id": f"log_harvest_{len(self.entries) + 1}",
            "type": "harvest",
            "timestamp": datetime.now().isoformat(),
            "total_yield_quintals": yield_quintals,
            "yield_quintals_per_ha": round(yield_per_ha, 2),
            "status": "season_completed"
        }
        self.entries.append(entry)
        return entry

    def get_season_summary(self) -> Dict[str, Any]:
        total_water = sum(e.get("water_liters", 0.0) for e in self.entries if e["type"] == "irrigation")
        total_fert_kg = sum(e.get("quantity_kg", 0.0) for e in self.entries if e["type"] == "fertilizer")
        harvest_entry = next((e for e in self.entries if e["type"] == "harvest"), None)

        return {
            "plot_id": self.plot_id,
            "season_id": self.season_id,
            "total_events": len(self.entries),
            "total_water_consumed_liters": total_water,
            "total_fertilizer_applied_kg": total_fert_kg,
            "harvest_yield_quintals": harvest_entry.get("total_yield_quintals") if harvest_entry else None,
            "entries": self.entries
        }
