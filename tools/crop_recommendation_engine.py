import json
import os
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class CropRecommendationEngine:
    """
    Precision Agronomic Crop Recommendation & Suitability Scoring Engine
    Dynamically scores all 30 crops based on the farmer's entered:
    - Soil pH
    - Available N, P, K (kg/ha)
    - Season (Kharif, Rabi, Zaid, Summer, or All)
    - Ambient Temperature (°C)
    - Water Access / Expected Rainfall (mm)
    - Category Filter
    """
    def __init__(self, crops_path=None):
        path = crops_path or os.path.join(DATA_DIR, "crops.json")
        with open(path, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        self.crops = self.data.get("crops", [])

    def evaluate_all_crops(
        self,
        soil_ph: float,
        soil_n: float,
        soil_p: float,
        soil_k: float,
        season: str = "all",
        temperature_c: float = 25.0,
        water_access_mm: float = 600.0,
        category: str = "all",
        location_profile: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Evaluates and ranks all crops based on the farmer's real-time input.
        Returns a sorted list of crops with match percentages and dynamic explanations.
        """
        results = []
        season_clean = season.lower().split(" ")[0]
        cat_clean = category.lower().split(" ")[0]

        for crop in self.crops:
            c_group = crop.get("crop_group", "").lower()
            
            # 1. Category Filter Check
            if cat_clean not in ["all", "all categories"]:
                if cat_clean.startswith("cereal") and "cereal" not in c_group:
                    continue
                elif cat_clean.startswith("pulse") and "pulse" not in c_group:
                    continue
                elif cat_clean.startswith("oilseed") and "oilseed" not in c_group:
                    continue
                elif cat_clean.startswith("veg") and "vegetable" not in c_group:
                    continue
                elif (cat_clean.startswith("fruit") or cat_clean.startswith("spice")) and (
                    "fruit" not in c_group and "spice" not in c_group
                ):
                    continue
                elif (cat_clean.startswith("commercial") or cat_clean.startswith("fibre") or cat_clean.startswith("fiber")) and (
                    "commercial" not in c_group and "fibre" not in c_group
                ):
                    continue

            # 2. Season Compatibility Score (Weight: 20%)
            c_seasons = [s.lower() for s in crop.get("season", [])]
            season_aliases = {
                "kharif": {"kharif", "late_kharif"},
                "rabi": {"rabi"},
                "zaid": {"zaid", "summer"},
                "summer": {"zaid", "summer"},
            }
            target_seasons = season_aliases.get(season_clean, {season_clean})
            matched_seasons = [s for s in c_seasons if s in target_seasons]

            if season_clean in ["all", "all seasons"]:
                season_score = 100.0
                season_note = f"Suitable for {', '.join(s.replace('_', ' ').upper() for s in c_seasons)} sowing."
            elif "all_season" in c_seasons or matched_seasons:
                season_score = 100.0
                matched_label = (matched_seasons[0] if matched_seasons else season_clean).replace("_", " ").upper()
                season_note = f"Well-suited for {matched_label} sowing."
            else:
                # Season mismatch
                season_score = 15.0
                season_note = f"Season mismatch: Typically grown in {', '.join(s.replace('_', ' ').upper() for s in c_seasons)}."

            # 3. Soil pH Score (Weight: 35%)
            ph_min, ph_max = crop["optimum_ranges"]["ph"]
            if ph_min <= soil_ph <= ph_max:
                ph_score = 100.0
                ph_note = f"Soil pH {soil_ph} is within ideal range ({ph_min}–{ph_max})."
            elif soil_ph < ph_min:
                ph_diff = ph_min - soil_ph
                if ph_diff <= 0.5:
                    ph_score = 80.0
                    ph_note = f"Slightly acidic (pH {soil_ph} vs {ph_min} min). Minor lime helpful."
                elif ph_diff <= 1.2:
                    ph_score = 50.0
                    ph_note = f"Acidic soil gap (pH {soil_ph}). Requires {int(ph_diff * 1000)} kg/ha Lime amendment."
                else:
                    ph_score = 10.0
                    ph_note = f"Strongly acidic soil (pH {soil_ph}) is toxic/stressful for {crop['name']}."
            else: # soil_ph > ph_max
                ph_diff = soil_ph - ph_max
                if ph_diff <= 0.5:
                    ph_score = 80.0
                    ph_note = f"Slightly alkaline (pH {soil_ph} vs {ph_max} max). Tolerable with organic manure."
                elif ph_diff <= 1.2:
                    ph_score = 45.0
                    ph_note = f"Alkaline soil stress (pH {soil_ph}). Risk of iron/zinc micronutrient lockout."
                else:
                    ph_score = 10.0
                    ph_note = f"Strongly alkaline/saline soil (pH {soil_ph}) exceeds crop tolerance."

            # 4. Temperature Score (Weight: 25%)
            t_min, t_max = crop["optimum_ranges"]["temperature_c"]
            if t_min <= temperature_c <= t_max:
                temp_score = 100.0
                temp_note = f"Temperature {temperature_c}°C matches optimal {t_min}–{t_max}°C."
            elif temperature_c < t_min:
                t_diff = t_min - temperature_c
                if t_diff <= 3.0:
                    temp_score = 75.0
                    temp_note = f"Slightly cooler than optimum ({t_min}°C min), but manageable."
                else:
                    temp_score = 20.0
                    temp_note = f"Too cold ({temperature_c}°C). Cold stress will delay vegetative emergence."
            else: # temperature_c > t_max
                t_diff = temperature_c - t_max
                if t_diff <= 3.0:
                    temp_score = 70.0
                    temp_note = f"Slightly warmer than optimum ({t_max}°C max). Requires steady moisture."
                else:
                    temp_score = 15.0
                    temp_note = f"Extreme heat ({temperature_c}°C exceeds {t_max}°C). High flower drop risk."

            # 5. Water Access Score (Weight: 15%)
            w_min, w_max = crop.get("seasonal_water_requirement_mm", [400, 800])
            if water_access_mm >= w_min:
                water_score = 100.0
                water_note = f"Water access ({water_access_mm} mm) covers crop requirement ({w_min}–{w_max} mm)."
            elif water_access_mm >= (w_min * 0.75):
                water_score = 70.0
                water_note = f"Moderate water deficit. Requires supplemental irrigation at flowering."
            else:
                water_score = 30.0
                water_note = f"High water deficit (Needs {w_min} mm vs {water_access_mm} mm available)."

            # 6. Soil NPK Compatibility Score (Weight: 15%)
            def _nutrient_score(actual: float, opt_range: List[float]) -> float:
                lo, hi = opt_range
                if lo <= actual <= hi:
                    return 100.0
                if actual < lo:
                    if lo <= 0:
                        return 100.0
                    ratio = actual / lo
                    return max(25.0, round(ratio * 100.0, 1))
                # Above upper bound: mild excess penalty
                if hi <= 0:
                    return 70.0
                excess_ratio = (actual - hi) / hi
                return max(40.0, round(100.0 - min(60.0, excess_ratio * 40.0), 1))

            opt = crop["optimum_ranges"]
            n_range = opt.get("n_kg_ha", [40, 120])
            p_range = opt.get("p_kg_ha", [20, 60])
            k_range = opt.get("k_kg_ha", [20, 60])

            n_score = _nutrient_score(soil_n, n_range)
            p_score = _nutrient_score(soil_p, p_range)
            k_score = _nutrient_score(soil_k, k_range)
            npk_score = round((n_score + p_score + k_score) / 3.0, 1)

            npk_gaps = []
            if soil_n < n_range[0]:
                npk_gaps.append(f"low N ({soil_n:.0f} vs {n_range[0]} kg/ha)")
            elif soil_n > n_range[1]:
                npk_gaps.append(f"high N ({soil_n:.0f} vs {n_range[1]} kg/ha)")
            if soil_p < p_range[0]:
                npk_gaps.append(f"low P ({soil_p:.0f} vs {p_range[0]} kg/ha)")
            elif soil_p > p_range[1]:
                npk_gaps.append(f"high P ({soil_p:.0f} vs {p_range[1]} kg/ha)")
            if soil_k < k_range[0]:
                npk_gaps.append(f"low K ({soil_k:.0f} vs {k_range[0]} kg/ha)")
            elif soil_k > k_range[1]:
                npk_gaps.append(f"high K ({soil_k:.0f} vs {k_range[1]} kg/ha)")

            if not npk_gaps:
                npk_note = f"NPK ({soil_n:.0f}/{soil_p:.0f}/{soil_k:.0f} kg/ha) matches optimum range."
            else:
                npk_note = f"Adjust nutrients in Mode B: {', '.join(npk_gaps)}."

            # 7. Location Track Record, 5-Year Historical Weather & Crop Rotation (when location_profile provided)
            location_score = None
            location_note = ""
            weather_comparison_note = ""
            rotation_note = ""
            is_local_traditional = False

            if location_profile:
                district = location_profile.get("district", "Your area")
                trad_crops = set(location_profile.get("traditional_crops", []))
                div_crops = set(location_profile.get("division_crops", []))
                soil_type = location_profile.get("soil_type", "local soil")
                hist_sw = location_profile.get("historical_season_weather", {}) or {}
                prev_crop = (location_profile.get("previous_crop") or "none").lower().strip()

                if crop["id"] in trad_crops:
                    location_score = 100.0
                    is_local_traditional = True
                    location_note = f"Proven crop historically grown in {district} on {soil_type}."
                elif crop["id"] in div_crops:
                    location_score = 80.0
                    location_note = f"Well-adapted to {location_profile.get('division_name', 'your division')} agro-climatic conditions."
                else:
                    location_score = 55.0
                    location_note = f"Less common traditionally in {district} ({soil_type}); confirm local market & seed availability with KVK."

                # Compare crop optimum vs 5-year historical seasonal weather for this location
                hist_t = hist_sw.get("avg_temp_c")
                hist_r = hist_sw.get("avg_rainfall_mm")
                weather_parts = []
                if hist_t is not None:
                    if t_min <= hist_t <= t_max:
                        weather_parts.append(f"5-yr avg temp {hist_t:.1f}°C fits ideal {t_min}–{t_max}°C")
                    else:
                        weather_parts.append(f"5-yr avg temp {hist_t:.1f}°C is outside ideal {t_min}–{t_max}°C")
                if hist_r is not None:
                    weather_parts.append(f"5-yr seasonal rain {hist_r:.0f} mm (crop needs {w_min}–{w_max} mm)")
                if weather_parts:
                    weather_comparison_note = f"{district} History (2021–25): " + " · ".join(weather_parts) + "."

                # Rotation hint if same as last season's crop
                if prev_crop not in ("", "none") and prev_crop == crop["id"]:
                    rotation_note = f"Rotation tip: You grew {crop['name']} last season. Rotating with a pulse/legume (e.g., Soybean, Gram, Tur) helps rebuild nitrogen and break pest cycles."

                # Location-aware weighted score (uses 5-year history + local crop & soil fit)
                composite_score = (
                    (ph_score * 0.25) +
                    (season_score * 0.20) +
                    (temp_score * 0.15) +
                    (water_score * 0.15) +
                    (npk_score * 0.10) +
                    (location_score * 0.15)
                )
            else:
                # Default weighted score (backward compatible when no location selected)
                composite_score = (
                    (ph_score * 0.30) +
                    (season_score * 0.20) +
                    (temp_score * 0.20) +
                    (water_score * 0.15) +
                    (npk_score * 0.15)
                )

            # Agronomic guardrail: good soil chemistry cannot rescue a crop
            # when BOTH sowing season and ambient temperature are uncorrectably wrong.
            if season_score <= 15.0 and temp_score <= 20.0:
                composite_score = min(composite_score, 40.0)

            # Assign Status & Badge
            if composite_score >= 85.0:
                status_label = "Highly Recommended"
                status_color = "green"
                suitability_level = "HIGH"
            elif composite_score >= 65.0:
                status_label = "Good Match (With Management)"
                status_color = "amber"
                suitability_level = "MODERATE"
            elif composite_score >= 45.0:
                status_label = "Marginal Suitability"
                status_color = "orange"
                suitability_level = "LOW"
            else:
                status_label = "Not Recommended"
                status_color = "red"
                suitability_level = "UNSUITABLE"

            results.append({
                "crop": crop,
                "crop_id": crop["id"],
                "name": crop["name"],
                "hindi_name": crop.get("hindi_name", ""),
                "marathi_name": crop.get("marathi_name", ""),
                "crop_group": crop.get("crop_group", ""),
                "suitability_score": round(composite_score, 1),
                "suitability_level": suitability_level,
                "status_label": status_label,
                "status_color": status_color,
                "ph_score": ph_score,
                "ph_note": ph_note,
                "temp_score": temp_score,
                "temp_note": temp_note,
                "season_score": season_score,
                "season_note": season_note,
                "water_score": water_score,
                "water_note": water_note,
                "npk_score": npk_score,
                "npk_note": npk_note,
                "location_score": location_score,
                "location_note": location_note,
                "weather_comparison_note": weather_comparison_note,
                "rotation_note": rotation_note,
                "is_local_traditional": is_local_traditional,
                "duration": crop.get("duration", "N/A"),
                "practical_suggestions": crop.get("practical_suggestions", ""),
                "important_caveats": crop.get("important_caveats", "")
            })

        # Sort dynamically by highest suitability score
        results.sort(key=lambda x: x["suitability_score"], reverse=True)
        return results
