import json
import requests
from typing import Dict, Any

class SoilGridsClient:
    """
    Fetches regional soil estimates from ISRIC SoilGrids 2.0 REST API.
    Used only as a labelled fallback estimate when no laboratory soil test exists.
    """
    BASE_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"

    @staticmethod
    def fetch_soil_estimate(lat: float, lon: float) -> Dict[str, Any]:
        params = {
            "lat": lat,
            "lon": lon,
            "property": ["phh2o", "nitrogen", "soc"],
            "depth": "0-30cm",
            "value": "mean"
        }
        
        try:
            response = requests.get(SoilGridsClient.BASE_URL, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                properties = data.get("properties", {}).get("layers", [])
                
                ph_val = None
                n_val = None
                soc_val = None

                for layer in properties:
                    name = layer.get("name")
                    depths = layer.get("depths", [])
                    if depths:
                        mean_val = depths[0].get("values", {}).get("mean")
                        if mean_val is not None:
                            if name == "phh2o":
                                # SoilGrids pH is stored as pH*10
                                ph_val = round(mean_val / 10.0, 1)
                            elif name == "nitrogen":
                                # Nitrogen in cg/kg converted to approximate kg/ha available
                                n_val = round((mean_val / 100.0) * 0.45, 1)
                            elif name == "soc":
                                # Soil Organic Carbon in dg/kg -> %
                                soc_val = round(mean_val / 100.0, 2)

                return {
                    "source": "estimate",
                    "label": "SoilGrids Regional Estimate (Labelled Fallback)",
                    "verified": False,
                    "latitude": lat,
                    "longitude": lon,
                    "ph": ph_val or 6.8,
                    "n_kg_ha": n_val or 45.0,
                    "p_kg_ha": 22.0,  # Estimated default median for tropical soils
                    "k_kg_ha": 35.0,
                    "organic_carbon_pct": soc_val or 0.65,
                    "note": "Advisory only. Confirm with your local KVK / soil testing lab."
                }
        except Exception:
            # Safe resilient fallback when offline or in weak internet
            pass

        # Resilient default estimate for Indian agro-climatic zones
        return {
            "source": "estimate",
            "label": "SoilGrids Regional Estimate (Offline Baseline)",
            "verified": False,
            "latitude": lat,
            "longitude": lon,
            "ph": 6.8,
            "n_kg_ha": 42.0,
            "p_kg_ha": 20.0,
            "k_kg_ha": 30.0,
            "organic_carbon_pct": 0.60,
            "note": "Advisory only. Confirm with your local KVK / soil testing lab."
        }

if __name__ == "__main__":
    est = SoilGridsClient.fetch_soil_estimate(18.5204, 73.8567) # Pune, Maharashtra
    print(json.dumps(est, indent=2))
