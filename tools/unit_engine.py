import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

def load_units():
    with open(os.path.join(DATA_DIR, "units.json"), "r", encoding="utf-8") as f:
        return json.load(f)

def convert_to_hectares(area: float, unit: str, state: str = "default") -> float:
    """
    Converts any regional land area to Hectares (ha).
    Supported units: 'hectare', 'acre', 'guntha', 'bigha'
    """
    units_data = load_units()
    unit_lower = unit.lower().strip()
    
    if unit_lower in units_data["standard_units"]:
        factor = units_data["standard_units"][unit_lower]["factor_to_ha"]
        return area * factor
    
    if unit_lower == "bigha":
        bigha_table = units_data["bigha_by_state"]
        state_key = state.lower().strip()
        if state_key in bigha_table:
            factor = bigha_table[state_key]["factor_to_ha"]
        else:
            factor = bigha_table["default"]["factor_to_ha"]
        return area * factor
        
    raise ValueError(f"Unknown land unit: {unit}")

def convert_from_hectares(area_ha: float, target_unit: str, state: str = "default") -> float:
    units_data = load_units()
    target_lower = target_unit.lower().strip()
    
    if target_lower in units_data["standard_units"]:
        factor = units_data["standard_units"][target_lower]["factor_to_ha"]
        return area_ha / factor
        
    if target_lower == "bigha":
        bigha_table = units_data["bigha_by_state"]
        state_key = state.lower().strip()
        factor = bigha_table.get(state_key, bigha_table["default"])["factor_to_ha"]
        return area_ha / factor

    raise ValueError(f"Unknown target unit: {target_unit}")
