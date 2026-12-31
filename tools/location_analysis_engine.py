#!/usr/bin/env python3
"""
Location-Aware Agro-Climatic & Historical Analysis Engine
Focus: Maharashtra (34 agricultural districts across 5 divisions).

Provides:
1. District-level historical weather baseline (Open-Meteo ERA5 2021-2025).
2. Live coordinate-level historical weather lookup via Open-Meteo Archive API.
3. Typical district soil type, texture, pH range, and traditionally grown crops.
4. Comparison of current/entered farmer inputs against 5-year historical conditions.
"""

import json
import math
import os
from collections import defaultdict
from typing import Any, Dict, List, Optional

import requests

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


class LocationAnalysisEngine:
    def __init__(
        self,
        districts_path: Optional[str] = None,
        regions_path: Optional[str] = None,
    ):
        self.districts_path = districts_path or os.path.join(DATA_DIR, "maharashtra_districts.json")
        self.regions_path = regions_path or os.path.join(DATA_DIR, "maharashtra_regions.json")

        self.districts: Dict[str, Dict[str, Any]] = {}
        self.regions: Dict[str, Dict[str, Any]] = {}
        self.meta: Dict[str, Any] = {}

        if os.path.exists(self.districts_path):
            with open(self.districts_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.meta = {k: v for k, v in raw.items() if k != "districts"}
            self.districts = raw.get("districts", {})

        if os.path.exists(self.regions_path):
            with open(self.regions_path, "r", encoding="utf-8") as f:
                self.regions = json.load(f).get("regions", {})

    def list_districts(self, division: Optional[str] = None) -> List[str]:
        if not division:
            return sorted(self.districts.keys())
        return [name for name, info in self.districts.items() if info.get("division") == division]

    def get_district_profile(self, district_name: str) -> Optional[Dict[str, Any]]:
        if not district_name:
            return None
        if district_name in self.districts:
            prof = dict(self.districts[district_name])
            prof["district"] = district_name
            div = prof.get("division")
            if div in self.regions:
                prof["division_name"] = self.regions[div]["short_name"]
                prof["sau"] = self.regions[div]["sau"]
                prof["division_crops"] = self.regions[div].get("key_crop_ids", [])
            return prof
        # Case-insensitive lookup
        target = district_name.strip().lower()
        for name, info in self.districts.items():
            if name.lower() == target:
                prof = dict(info)
                prof["district"] = name
                div = prof.get("division")
                if div in self.regions:
                    prof["division_name"] = self.regions[div]["short_name"]
                    prof["sau"] = self.regions[div]["sau"]
                    prof["division_crops"] = self.regions[div].get("key_crop_ids", [])
                return prof
        return None

    def find_nearest_district(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        best_name = None
        best_dist = float("inf")
        for name, info in self.districts.items():
            d = math.hypot(lat - info["lat"], lon - info["lon"])
            if d < best_dist:
                best_dist = d
                best_name = name
        return self.get_district_profile(best_name) if best_name else None

    @staticmethod
    def normalize_season_key(season: str) -> str:
        s = (season or "all").lower().strip().split(" ")[0]
        if s in ("zaid", "summer"):
            return "zaid"
        if s in ("kharif", "late_kharif", "monsoon"):
            return "kharif"
        if s in ("rabi", "winter"):
            return "rabi"
        return "all"

    def get_seasonal_weather(
        self,
        profile: Dict[str, Any],
        season: str = "all",
        live_weather_override: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        hw = live_weather_override or profile.get("historical_weather")
        if not hw:
            return {
                "available": False,
                "season": self.normalize_season_key(season),
                "avg_temp_c": 26.0,
                "avg_rainfall_mm": 650.0,
                "avg_humidity_pct": 65.0,
                "annual_rainfall_avg_mm": 650.0,
                "source": "Fallback baseline (weather data unavailable)",
            }

        s_key = self.normalize_season_key(season)
        seasons = hw.get("seasons", {})
        if s_key in seasons:
            st = seasons[s_key]
            return {
                "available": True,
                "season": s_key,
                "avg_temp_c": st.get("avg_temp_c"),
                "avg_max_temp_c": st.get("avg_max_temp_c"),
                "avg_min_temp_c": st.get("avg_min_temp_c"),
                "avg_rainfall_mm": st.get("avg_rainfall_mm", 0.0),
                "avg_humidity_pct": st.get("avg_humidity_pct"),
                "rainfall_by_year_mm": st.get("rainfall_by_year_mm", {}),
                "annual_rainfall_avg_mm": hw.get("annual_rainfall_avg_mm"),
                "annual_rainfall_by_year_mm": hw.get("annual_rainfall_by_year_mm", {}),
                "source": hw.get("source", "Open-Meteo ERA5 Reanalysis"),
                "years": hw.get("years", [2021, 2022, 2023, 2024, 2025]),
            }

        return {
            "available": True,
            "season": "all",
            "avg_temp_c": hw.get("annual_temp_avg_c"),
            "avg_max_temp_c": None,
            "avg_min_temp_c": None,
            "avg_rainfall_mm": hw.get("annual_rainfall_avg_mm", 0.0),
            "avg_humidity_pct": seasons.get("kharif", {}).get("avg_humidity_pct"),
            "rainfall_by_year_mm": hw.get("annual_rainfall_by_year_mm", {}),
            "annual_rainfall_avg_mm": hw.get("annual_rainfall_avg_mm"),
            "annual_rainfall_by_year_mm": hw.get("annual_rainfall_by_year_mm", {}),
            "source": hw.get("source", "Open-Meteo ERA5 Reanalysis"),
            "years": hw.get("years", [2021, 2022, 2023, 2024, 2025]),
        }

    def build_recommendation_context(
        self,
        district_name: str,
        season: str = "all",
        irrigation_source: str = "Medium / Rainfed Canal (~650 mm)",
        previous_crop: str = "none",
        live_weather_override: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        profile = self.get_district_profile(district_name)
        if not profile:
            return None
        sw = self.get_seasonal_weather(profile, season, live_weather_override=live_weather_override)
        return {
            "district": profile["district"],
            "division": profile.get("division"),
            "division_name": profile.get("division_name", "Maharashtra"),
            "lat": profile.get("lat"),
            "lon": profile.get("lon"),
            "soil_type": profile.get("soil_type"),
            "soil_texture_key": profile.get("soil_texture_key"),
            "typical_ph": profile.get("typical_ph", [6.5, 7.5]),
            "typical_oc_pct": profile.get("typical_oc_pct", 0.5),
            "traditional_crops": profile.get("traditional_crops", []),
            "division_crops": profile.get("division_crops", []),
            "sau": profile.get("sau", "State Agricultural University"),
            "notes": profile.get("notes", ""),
            "irrigation_source": irrigation_source,
            "previous_crop": (previous_crop or "none").lower().strip(),
            "historical_season_weather": sw,
            "annual_rainfall_avg_mm": sw.get("annual_rainfall_avg_mm"),
        }

    def compare_with_history(
        self,
        profile: Dict[str, Any],
        season: str,
        entered_temp_c: float,
        entered_ph: float,
        entered_water_mm: float,
        live_weather_override: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        sw = self.get_seasonal_weather(profile, season, live_weather_override=live_weather_override)
        insights: List[str] = []
        dname = profile.get("district", "your location")
        s_label = "Annual" if sw["season"] == "all" else ("Zaid/Summer" if sw["season"] == "zaid" else sw["season"].title())

        if sw.get("avg_temp_c") is not None:
            diff = entered_temp_c - sw["avg_temp_c"]
            if abs(diff) <= 1.0:
                insights.append(
                    f"Temperature {entered_temp_c:.1f}°C matches {dname}'s 5-year {s_label} average ({sw['avg_temp_c']:.1f}°C)."
                )
            elif diff > 0:
                insights.append(
                    f"Temperature {entered_temp_c:.1f}°C is {diff:.1f}°C warmer than {dname}'s 5-year {s_label} average ({sw['avg_temp_c']:.1f}°C)."
                )
            else:
                insights.append(
                    f"Temperature {entered_temp_c:.1f}°C is {abs(diff):.1f}°C cooler than {dname}'s 5-year {s_label} average ({sw['avg_temp_c']:.1f}°C)."
                )

        hist_rain = sw.get("avg_rainfall_mm")
        if hist_rain is not None:
            if entered_water_mm >= hist_rain:
                insights.append(
                    f"Available water (~{entered_water_mm:.0f} mm) meets or exceeds {dname}'s 5-year {s_label} rainfall ({hist_rain:.0f} mm)."
                )
            else:
                insights.append(
                    f"Available water (~{entered_water_mm:.0f} mm) is below {dname}'s 5-year {s_label} rainfall ({hist_rain:.0f} mm); consider drought-tolerant crops or irrigation planning."
                )

        ph_min, ph_max = profile.get("typical_ph", [6.5, 7.5])
        if ph_min <= entered_ph <= ph_max:
            insights.append(
                f"Soil pH {entered_ph:.1f} is typical for {dname}'s {profile.get('soil_type', 'local soil')} ({ph_min}–{ph_max})."
            )
        else:
            direction = "more acidic" if entered_ph < ph_min else "more alkaline"
            insights.append(
                f"Soil pH {entered_ph:.1f} is {direction} than {dname}'s typical range ({ph_min}–{ph_max}) — verify via lab soil test."
            )

        return insights

    @staticmethod
    def fetch_live_weather_history(lat: float, lon: float, start_date: str = "2021-01-01", end_date: str = "2025-12-31") -> Dict[str, Any]:
        """
        Fetches real 5-year daily weather from Open-Meteo Archive API for exact GPS coordinates.
        """
        url = "https://archive-api.open-meteo.com/v1/archive"
        params = {
            "latitude": lat,
            "longitude": lon,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
            "timezone": "Asia/Kolkata",
        }
        resp = requests.get(url, params=params, timeout=20)
        resp.raise_for_status()
        daily = resp.json()["daily"]

        times = daily["time"]
        t_mean = daily["temperature_2m_mean"]
        t_max = daily["temperature_2m_max"]
        t_min = daily["temperature_2m_min"]
        precip = daily["precipitation_sum"]
        rh = daily.get("relative_humidity_2m_mean", [None] * len(times))

        rain_by_year = defaultdict(float)
        temp_by_year = defaultdict(list)
        season_stats = {
            s: {"t_mean": [], "t_max": [], "t_min": [], "rh": [], "rain_by_year": defaultdict(float)}
            for s in ("kharif", "rabi", "zaid")
        }

        for i, dstr in enumerate(times):
            year = int(dstr[:4])
            month = int(dstr[5:7])
            s = "kharif" if month in (6, 7, 8, 9, 10) else ("rabi" if month in (11, 12, 1, 2) else "zaid")
            rabi_year = year + 1 if (s == "rabi" and month in (11, 12)) else year
            if precip[i] is not None:
                rain_by_year[year] += float(precip[i])
                season_stats[s]["rain_by_year"][rabi_year if s == "rabi" else year] += float(precip[i])
            if t_mean[i] is not None:
                temp_by_year[year].append(float(t_mean[i]))
                season_stats[s]["t_mean"].append(float(t_mean[i]))
            if t_max[i] is not None:
                season_stats[s]["t_max"].append(float(t_max[i]))
            if t_min[i] is not None:
                season_stats[s]["t_min"].append(float(t_min[i]))
            if rh[i] is not None:
                season_stats[s]["rh"].append(float(rh[i]))

        def _avg(vals):
            return round(sum(vals) / len(vals), 1) if vals else None

        seasons_out = {}
        for s, st in season_stats.items():
            rdict = dict(st["rain_by_year"])
            if s == "rabi":
                rdict = {y: v for y, v in rdict.items() if 2022 <= y <= 2025}
            avg_rain = round(sum(rdict.values()) / len(rdict), 1) if rdict else 0.0
            seasons_out[s] = {
                "avg_temp_c": _avg(st["t_mean"]),
                "avg_max_temp_c": _avg(st["t_max"]),
                "avg_min_temp_c": _avg(st["t_min"]),
                "avg_rainfall_mm": avg_rain,
                "avg_humidity_pct": _avg(st["rh"]),
                "rainfall_by_year_mm": {str(y): round(v, 1) for y, v in sorted(rdict.items())},
            }

        return {
            "years": sorted(rain_by_year.keys()),
            "source": f"Open-Meteo Live Archive ({lat:.4f}, {lon:.4f}, {start_date[:4]}-{end_date[:4]})",
            "annual_rainfall_avg_mm": round(sum(rain_by_year.values()) / max(1, len(rain_by_year)), 1),
            "annual_rainfall_by_year_mm": {str(y): round(v, 1) for y, v in sorted(rain_by_year.items())},
            "annual_temp_avg_c": _avg([v for vals in temp_by_year.values() for v in vals]),
            "annual_temp_by_year_c": {str(y): _avg(v) for y, v in sorted(temp_by_year.items())},
            "seasons": seasons_out,
        }
