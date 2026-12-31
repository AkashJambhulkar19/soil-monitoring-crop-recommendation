import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

SOIL_TEXTURE_DATABASE = {
    "sand": {
        "name": "Sand",
        "description": "Very coarse, rapid drainage, low water holding capacity",
        "field_capacity_pct": 10.0,
        "permanent_wilting_point_pct": 5.0,
        "available_water_capacity_pct": 5.0,
        "typical_infiltration_rate_mm_hr": 30.0
    },
    "sandy_loam": {
        "name": "Sandy Loam",
        "description": "Moderately coarse, good aeration, fair water retention",
        "field_capacity_pct": 18.0,
        "permanent_wilting_point_pct": 8.0,
        "available_water_capacity_pct": 10.0,
        "typical_infiltration_rate_mm_hr": 20.0
    },
    "loam": {
        "name": "Loam",
        "description": "Ideal agricultural soil, balanced drainage and water holding",
        "field_capacity_pct": 28.0,
        "permanent_wilting_point_pct": 14.0,
        "available_water_capacity_pct": 14.0,
        "typical_infiltration_rate_mm_hr": 13.0
    },
    "silt_loam": {
        "name": "Silt Loam",
        "description": "Fine textured, smooth feel, high available water capacity",
        "field_capacity_pct": 31.0,
        "permanent_wilting_point_pct": 13.0,
        "available_water_capacity_pct": 18.0,
        "typical_infiltration_rate_mm_hr": 10.0
    },
    "clay_loam": {
        "name": "Clay Loam",
        "description": "Fine texture, substantial moisture retention, moderate drainage",
        "field_capacity_pct": 36.0,
        "permanent_wilting_point_pct": 22.0,
        "available_water_capacity_pct": 14.0,
        "typical_infiltration_rate_mm_hr": 8.0
    },
    "clay": {
        "name": "Clay / Black Cotton Soil",
        "description": "Very fine, high swelling/shrinking, high total water but tight retention",
        "field_capacity_pct": 42.0,
        "permanent_wilting_point_pct": 28.0,
        "available_water_capacity_pct": 14.0,
        "typical_infiltration_rate_mm_hr": 5.0
    }
}

MOISTURE_GUIDANCE = {
    "_disclaimer": "Advisory only. Confirm with your local KVK / irrigation engineer.",
    "core_principles": [
        "Do not store one universal optimal soil-moisture percentage for each crop. The same volumetric water content (VWC %) can represent saturated wet soil in sand and bone-dry soil in clay.",
        "Available Water Fraction (FAW) determines actual plant accessibility: FAW = (VWC - PWP) / (FC - PWP).",
        "Seasonal water requirement is an indicative crop water-use range in mm/season, not a direct single-event irrigation dose.",
        "1 mm water over 1 hectare = 10,000 litres. 1 mm over 1 acre ≈ 4,047 litres."
    ],
    "soil_textures": SOIL_TEXTURE_DATABASE,
    "depletion_thresholds": {
        "critical_stages_faw": 0.60,
        "general_vegetative_faw": 0.50,
        "drought_tolerant_faw": 0.40
    },
    "sensor_sanity_limits": {
        "min_plausible_vwc_pct": 2.0,
        "max_plausible_vwc_pct": 60.0
    }
}

class MoistureEngine:
    """
    Precision Soil Moisture & Hydrological Physics Engine
    Computes Fraction of Available Water (FAW), evaluates texture-dependent water availability,
    converts depth (mm) to volumetric litres, and enforces sensor sanity safety.
    """
    def __init__(self, guide_data=None):
        self.data = guide_data or MOISTURE_GUIDANCE
        self.textures = self.data["soil_textures"]

    def calculate_faw(self, vwc_pct: float, soil_texture: str = "loam") -> dict:
        """
        Calculates Fraction of Available Water (FAW) and interprets water availability.
        FAW = (VWC - PWP) / (FC - PWP)
        """
        tex_key = soil_texture.lower().replace(" ", "_").replace("/", "_")
        tex_info = self.textures.get(tex_key, self.textures["loam"])

        fc = tex_info["field_capacity_pct"]
        pwp = tex_info["permanent_wilting_point_pct"]
        awc = fc - pwp

        # Sensor Sanity Check
        sanity = self.data.get("sensor_sanity_limits", {})
        if vwc_pct < sanity.get("min_plausible_vwc_pct", 2.0) or vwc_pct > sanity.get("max_plausible_vwc_pct", 60.0):
            return {
                "valid": False,
                "status": "SENSOR_ERROR",
                "message": f"Implausible VWC reading ({vwc_pct:.1f}%). Flag sensor uncertainty for physical inspection.",
                "faw": 0.0,
                "vwc_pct": vwc_pct,
                "soil_texture": tex_info["name"]
            }

        # Calculate FAW
        faw = (vwc_pct - pwp) / awc if awc > 0 else 0.0
        faw_clamped = max(0.0, min(1.2, faw))

        if vwc_pct <= pwp:
            condition = "Permanent Wilting Point (Severe Stress)"
            action = "Immediate irrigation required to avoid permanent plant damage."
            urgency = "CRITICAL"
        elif faw_clamped < 0.40:
            condition = "Moisture Deficit (Yield Stress)"
            action = "Irrigate promptly; available water depleted below safe buffer."
            urgency = "HIGH"
        elif faw_clamped < 0.75:
            condition = "Adequate Plant Available Moisture"
            action = "Optimal moisture zone. Monitor weather and scheduled cycle."
            urgency = "OPTIMAL"
        elif faw_clamped <= 1.05:
            condition = "Field Capacity (Well Watered)"
            action = "Soil at full water-holding capacity. No irrigation required."
            urgency = "SUFFICIENT"
        else:
            condition = "Near Saturation / Potential Waterlogging"
            action = "Risk of root hypoxia. Ensure field drainage channels are open."
            urgency = "SURPLUS"

        return {
            "valid": True,
            "vwc_pct": vwc_pct,
            "soil_texture": tex_info["name"],
            "field_capacity_pct": fc,
            "permanent_wilting_point_pct": pwp,
            "available_water_capacity_pct": awc,
            "faw": round(faw_clamped, 2),
            "faw_percent": round(faw_clamped * 100, 1),
            "condition": condition,
            "urgency": urgency,
            "action": action,
            "explanation": f"In {tex_info['name']}, FC is {fc}% and PWP is {pwp}%. At {vwc_pct:.1f}% VWC, the plant has access to {faw_clamped*100:.1f}% of total available water."
        }

    @staticmethod
    def depth_to_volume_liters(depth_mm: float, area_value: float, unit: str = "hectare", state: str = "default") -> dict:
        """
        Converts irrigation or rainfall depth (mm) to volumetric water in litres.
        1 mm over 1 ha = 10,000 L
        1 mm over 1 acre = 4,046.86 L
        """
        unit_lower = unit.lower().strip()
        if unit_lower in ["ha", "hectare", "hectares"]:
            area_ha = area_value
            liters = depth_mm * area_value * 10000.0
        elif unit_lower in ["acre", "acres"]:
            area_ha = area_value * 0.4047
            liters = depth_mm * area_value * 4046.856
        elif unit_lower in ["guntha", "gunthas"]:
            area_ha = area_value * 0.010117
            liters = depth_mm * area_ha * 10000.0
        elif unit_lower == "bigha":
            from tools.unit_engine import convert_to_hectares
            area_ha = convert_to_hectares(area_value, "bigha", state)
            liters = depth_mm * area_ha * 10000.0
        else:
            raise ValueError(f"Unsupported land unit for water volume: {unit}")

        return {
            "depth_mm": depth_mm,
            "area_input": area_value,
            "unit": unit,
            "area_ha": round(area_ha, 4),
            "volume_liters": round(liters, 1),
            "cubic_meters": round(liters / 1000.0, 2)
        }
