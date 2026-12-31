#!/usr/bin/env python3
"""
Fetches REAL 5-year historical weather data (2021-2025) from Open-Meteo Archive API
(ERA5 Reanalysis) for all 34 agricultural districts of Maharashtra, and combines it
with district-level indicative soil & traditional crop reference profiles.

Saves output to: data/maharashtra_districts.json
"""

import json
import os
import time
from collections import defaultdict
from typing import Dict, Any, List
import requests

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_PATH = os.path.join(BASE_DIR, "data", "maharashtra_districts.json")

# Representative HQ coordinates, indicative soil profile, and traditional crops per district.
# Soil and traditional crop fields carry verified: false (confirm with local KVK / soil lab).
DISTRICTS: Dict[str, Dict[str, Any]] = {
    # North Maharashtra (Khandesh / Nashik Division)
    "Nashik": {
        "division": "north_maharashtra", "lat": 19.9975, "lon": 73.7898,
        "soil_type": "Medium Black & Alluvial Loam", "soil_texture_key": "loam",
        "typical_ph": [6.8, 7.8], "typical_oc_pct": 0.58, "drainage": "Moderate to good",
        "traditional_crops": ["onion", "tomato", "pomegranate", "wheat", "maize", "soybean", "groundnut", "rice"],
        "notes": "Onion & pomegranate belt; western ghats talukas (Igatpuri/Trimbak) receive much higher rain than eastern Nashik."
    },
    "Jalgaon": {
        "division": "north_maharashtra", "lat": 21.0077, "lon": 75.5626,
        "soil_type": "Medium-to-Deep Black Cotton Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.52, "drainage": "Moderate",
        "traditional_crops": ["banana", "cotton", "maize", "sorghum", "pigeon_pea", "wheat", "groundnut", "chickpea"],
        "notes": "Major banana (Tapi basin), cotton, and maize district with hot summers."
    },
    "Dhule": {
        "division": "north_maharashtra", "lat": 20.9042, "lon": 74.7749,
        "soil_type": "Medium Black Soil", "soil_texture_key": "loam",
        "typical_ph": [7.1, 8.1], "typical_oc_pct": 0.48, "drainage": "Moderate",
        "traditional_crops": ["cotton", "pearl_millet", "sorghum", "groundnut", "maize", "soybean", "onion", "chickpea"],
        "notes": "Semi-arid Khandesh zone; drought-tolerant bajra, jowar, cotton, and groundnut perform reliably."
    },
    "Nandurbar": {
        "division": "north_maharashtra", "lat": 21.3662, "lon": 74.2405,
        "soil_type": "Shallow-to-Medium Black & Light Loam", "soil_texture_key": "sandy_loam",
        "typical_ph": [6.5, 7.6], "typical_oc_pct": 0.55, "drainage": "Good",
        "traditional_crops": ["cotton", "sorghum", "maize", "chilli", "pigeon_pea", "groundnut", "rice", "soybean"],
        "notes": "Hilly western belts grow paddy & pulses; plains grow chilli, cotton, and maize."
    },

    # Western Maharashtra (Desh / Pune Division)
    "Pune": {
        "division": "western_maharashtra", "lat": 18.5204, "lon": 73.8567,
        "soil_type": "Medium Black & River-Basin Loam", "soil_texture_key": "loam",
        "typical_ph": [6.8, 7.8], "typical_oc_pct": 0.60, "drainage": "Good",
        "traditional_crops": ["sugarcane", "onion", "tomato", "wheat", "sorghum", "groundnut", "pomegranate", "chickpea", "rice", "potato"],
        "notes": "Western Maval/Mulshi is paddy; eastern Baramati/Shirur is semi-arid sugarcane, onion & pomegranate."
    },
    "Satara": {
        "division": "western_maharashtra", "lat": 17.6805, "lon": 74.0183,
        "soil_type": "Medium Black & Reddish Loam", "soil_texture_key": "loam",
        "typical_ph": [6.2, 7.5], "typical_oc_pct": 0.62, "drainage": "Good",
        "traditional_crops": ["sugarcane", "sorghum", "groundnut", "wheat", "soybean", "turmeric", "rice", "potato", "onion"],
        "notes": "High rainfall west (Mahabaleshwar/Patan), dry east (Man/Khatav) suited for jowar & bajra."
    },
    "Sangli": {
        "division": "western_maharashtra", "lat": 16.8524, "lon": 74.5815,
        "soil_type": "Medium-to-Deep Black Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.0, 8.0], "typical_oc_pct": 0.55, "drainage": "Moderate",
        "traditional_crops": ["sugarcane", "turmeric", "sorghum", "soybean", "groundnut", "wheat", "pomegranate", "maize", "chickpea"],
        "notes": "Krishna valley excels in sugarcane & turmeric; eastern talukas (Jat/Atpadi) favor pomegranate & jowar."
    },
    "Solapur": {
        "division": "western_maharashtra", "lat": 17.6599, "lon": 75.9064,
        "soil_type": "Shallow-to-Medium Black Calcareous Soil", "soil_texture_key": "loam",
        "typical_ph": [7.4, 8.4], "typical_oc_pct": 0.42, "drainage": "Moderate to good",
        "traditional_crops": ["sorghum", "pomegranate", "sugarcane", "chickpea", "onion", "wheat", "maize", "banana", "pigeon_pea"],
        "notes": "Classic rain-shadow region; famous for Rabi Jowar (Maldandi) and dryland pomegranate under drip."
    },
    "Kolhapur": {
        "division": "western_maharashtra", "lat": 16.7050, "lon": 74.2433,
        "soil_type": "Fertile Alluvial & Lateritic Loam", "soil_texture_key": "loam",
        "typical_ph": [5.8, 7.2], "typical_oc_pct": 0.72, "drainage": "Good",
        "traditional_crops": ["sugarcane", "rice", "groundnut", "soybean", "finger_millet", "wheat", "turmeric", "chilli"],
        "notes": "High rainfall western belt with fertile river valleys supporting sugarcane, paddy & groundnut."
    },
    "Ahilyanagar": {
        "division": "western_maharashtra", "lat": 19.0948, "lon": 74.7480,
        "soil_type": "Medium Black Soil", "soil_texture_key": "loam",
        "typical_ph": [7.1, 8.2], "typical_oc_pct": 0.46, "drainage": "Moderate",
        "traditional_crops": ["sugarcane", "onion", "sorghum", "pearl_millet", "wheat", "pomegranate", "soybean", "chickpea", "cotton", "tomato"],
        "notes": "Home to MPKV Rahuri; canal areas grow sugarcane & wheat, rain-shadow areas favor onion, bajra & gram."
    },

    # Vidarbha (Nagpur & Amravati Divisions)
    "Nagpur": {
        "division": "vidarbha", "lat": 21.1458, "lon": 79.0882,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.0, 8.0], "typical_oc_pct": 0.56, "drainage": "Slow to moderate",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "wheat", "chickpea", "sorghum", "rice", "chilli"],
        "notes": "Balanced Vidarbha rainfall supporting cotton, soybean, tur, and rabi wheat/gram."
    },
    "Amravati": {
        "division": "vidarbha", "lat": 20.9320, "lon": 77.7523,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.52, "drainage": "Slow to moderate",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "chickpea", "wheat", "sorghum", "green_gram", "black_gram"],
        "notes": "Major cotton-soybean-tur belt; deep clay retains moisture well for Rabi chickpea."
    },
    "Akola": {
        "division": "vidarbha", "lat": 20.7002, "lon": 77.0082,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.3, 8.3], "typical_oc_pct": 0.48, "drainage": "Slow",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "chickpea", "green_gram", "black_gram", "sorghum", "wheat"],
        "notes": "Home to Dr. PDKV Akola; classic Kharif pulse/oilseed and cotton zone."
    },
    "Buldhana": {
        "division": "vidarbha", "lat": 20.5292, "lon": 76.1842,
        "soil_type": "Medium-to-Deep Black Cotton Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.48, "drainage": "Moderate",
        "traditional_crops": ["cotton", "soybean", "maize", "pigeon_pea", "chickpea", "wheat", "onion", "green_gram"],
        "notes": "Transitional Vidarbha-Marathwada belt suited to soybean, cotton, maize & chickpea."
    },
    "Wardha": {
        "division": "vidarbha", "lat": 20.7453, "lon": 78.6022,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.2, 8.1], "typical_oc_pct": 0.54, "drainage": "Slow to moderate",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "wheat", "chickpea", "sorghum", "turmeric"],
        "notes": "Strong Kharif cotton-soybean-tur intercropping zone."
    },
    "Yavatmal": {
        "division": "vidarbha", "lat": 20.3888, "lon": 78.1204,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.1, 8.1], "typical_oc_pct": 0.50, "drainage": "Moderate",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "chickpea", "sorghum", "wheat", "turmeric"],
        "notes": "One of Maharashtra's largest rainfed cotton & pigeon pea districts."
    },
    "Washim": {
        "division": "vidarbha", "lat": 20.1114, "lon": 77.1310,
        "soil_type": "Medium-to-Deep Black Soil", "soil_texture_key": "clay",
        "typical_ph": [7.1, 8.1], "typical_oc_pct": 0.52, "drainage": "Moderate",
        "traditional_crops": ["soybean", "cotton", "pigeon_pea", "chickpea", "wheat", "green_gram", "black_gram", "turmeric"],
        "notes": "Major soybean-chickpea rotation belt with increasing turmeric cultivation."
    },
    "Chandrapur": {
        "division": "vidarbha", "lat": 19.9615, "lon": 79.2961,
        "soil_type": "Deep Black & Mixed Red-Black Soil", "soil_texture_key": "clay",
        "typical_ph": [6.6, 7.8], "typical_oc_pct": 0.58, "drainage": "Slow to moderate",
        "traditional_crops": ["rice", "cotton", "soybean", "pigeon_pea", "wheat", "chickpea", "chilli"],
        "notes": "Higher monsoon rain supports paddy in east and cotton/soybean in west."
    },
    "Bhandara": {
        "division": "vidarbha", "lat": 21.1702, "lon": 79.6489,
        "soil_type": "Alluvial & Clay-Loam Paddy Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [6.2, 7.4], "typical_oc_pct": 0.64, "drainage": "Slow",
        "traditional_crops": ["rice", "wheat", "chickpea", "pigeon_pea", "chilli", "soybean"],
        "notes": "Eastern Vidarbha 'Rice Bowl' with high monsoon rainfall and lake irrigation."
    },
    "Gondia": {
        "division": "vidarbha", "lat": 21.4624, "lon": 80.1961,
        "soil_type": "Clay-Loam & Silty Paddy Soil", "soil_texture_key": "silt_loam",
        "typical_ph": [6.0, 7.2], "typical_oc_pct": 0.66, "drainage": "Slow",
        "traditional_crops": ["rice", "wheat", "chickpea", "black_gram", "chilli", "pigeon_pea"],
        "notes": "Major paddy district receiving abundant monsoon rainfall."
    },
    "Gadchiroli": {
        "division": "vidarbha", "lat": 20.1809, "lon": 80.0030,
        "soil_type": "Red Loam & Clayey Valley Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [5.8, 7.0], "typical_oc_pct": 0.68, "drainage": "Moderate",
        "traditional_crops": ["rice", "cotton", "pigeon_pea", "maize", "black_gram", "chilli"],
        "notes": "High rainfall forest-fringe district dominated by Kharif paddy."
    },

    # Marathwada (Chhatrapati Sambhajinagar Division)
    "Chhatrapati Sambhajinagar": {
        "division": "marathwada", "lat": 19.8762, "lon": 75.3433,
        "soil_type": "Medium Black Cotton Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.48, "drainage": "Moderate",
        "traditional_crops": ["cotton", "maize", "soybean", "pigeon_pea", "sorghum", "pearl_millet", "wheat", "chickpea", "onion"],
        "notes": "Dry-to-moderate rainfed belt; strong maize, cotton, bajra, and soybean acreage."
    },
    "Jalna": {
        "division": "marathwada", "lat": 19.8347, "lon": 75.8816,
        "soil_type": "Medium-to-Deep Black Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.3, 8.2], "typical_oc_pct": 0.47, "drainage": "Moderate",
        "traditional_crops": ["cotton", "soybean", "maize", "pigeon_pea", "pearl_millet", "wheat", "chickpea", "sorghum"],
        "notes": "Seed-production hub with cotton, maize, soybean, and sweet lime/pulses."
    },
    "Parbhani": {
        "division": "marathwada", "lat": 19.2608, "lon": 76.7748,
        "soil_type": "Deep Black Cotton Soil (Vertisol)", "soil_texture_key": "clay",
        "typical_ph": [7.3, 8.3], "typical_oc_pct": 0.50, "drainage": "Slow to moderate",
        "traditional_crops": ["soybean", "cotton", "pigeon_pea", "sorghum", "chickpea", "green_gram", "black_gram", "turmeric", "wheat"],
        "notes": "Home to VNMKV Parbhani; deep black soils retain residual moisture for Rabi jowar & gram."
    },
    "Hingoli": {
        "division": "marathwada", "lat": 19.7173, "lon": 77.1494,
        "soil_type": "Deep Black Cotton Soil", "soil_texture_key": "clay",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.52, "drainage": "Moderate",
        "traditional_crops": ["soybean", "turmeric", "cotton", "pigeon_pea", "chickpea", "wheat", "green_gram"],
        "notes": "Prominent turmeric, soybean, and gram district."
    },
    "Nanded": {
        "division": "marathwada", "lat": 19.1383, "lon": 77.3210,
        "soil_type": "Deep Black Cotton Soil", "soil_texture_key": "clay",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.52, "drainage": "Slow to moderate",
        "traditional_crops": ["cotton", "soybean", "pigeon_pea", "turmeric", "sugarcane", "sorghum", "chickpea", "green_gram"],
        "notes": "Godavari basin supports cotton, soybean, turmeric, and sugarcane."
    },
    "Beed": {
        "division": "marathwada", "lat": 18.9891, "lon": 75.7601,
        "soil_type": "Shallow-to-Medium Black Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.3, 8.3], "typical_oc_pct": 0.44, "drainage": "Moderate",
        "traditional_crops": ["cotton", "soybean", "pearl_millet", "sorghum", "pigeon_pea", "sugarcane", "chickpea", "onion"],
        "notes": "Frequent dry spells make drought-tolerant bajra, jowar, tur, and moisture conservation vital."
    },
    "Latur": {
        "division": "marathwada", "lat": 18.4088, "lon": 76.5604,
        "soil_type": "Medium-to-Deep Black Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.2, 8.2], "typical_oc_pct": 0.50, "drainage": "Moderate",
        "traditional_crops": ["soybean", "pigeon_pea", "chickpea", "sorghum", "sugarcane", "green_gram", "black_gram", "sunflower"],
        "notes": "Major soybean and pulse processing hub of Maharashtra."
    },
    "Dharashiv": {
        "division": "marathwada", "lat": 18.1856, "lon": 76.0419,
        "soil_type": "Shallow-to-Medium Black Soil", "soil_texture_key": "clay_loam",
        "typical_ph": [7.3, 8.3], "typical_oc_pct": 0.45, "drainage": "Moderate",
        "traditional_crops": ["soybean", "pigeon_pea", "sorghum", "chickpea", "green_gram", "black_gram", "sugarcane", "onion"],
        "notes": "Semi-arid pulse and Rabi jowar belt; rain-skip irrigation saves critical groundwater."
    },

    # Konkan Division
    "Ratnagiri": {
        "division": "konkan", "lat": 16.9902, "lon": 73.3120,
        "soil_type": "Lateritic Acidic Soil", "soil_texture_key": "sandy_loam",
        "typical_ph": [5.2, 6.2], "typical_oc_pct": 0.80, "drainage": "Rapid",
        "traditional_crops": ["mango", "rice", "finger_millet", "banana", "brinjal", "okra", "black_gram"],
        "notes": "World-famous Alphonso mango & heavy-monsoon paddy belt on acidic lateritic soils."
    },
    "Sindhudurg": {
        "division": "konkan", "lat": 16.3492, "lon": 73.5594,
        "soil_type": "Lateritic Acidic Soil", "soil_texture_key": "sandy_loam",
        "typical_ph": [5.1, 6.1], "typical_oc_pct": 0.82, "drainage": "Rapid",
        "traditional_crops": ["mango", "rice", "finger_millet", "banana", "chilli", "okra", "black_gram"],
        "notes": "Very high monsoon rainfall (>3,000 mm); lime amendment helps acidic vegetable plots."
    },
    "Raigad": {
        "division": "konkan", "lat": 18.5158, "lon": 73.1822,
        "soil_type": "Coastal Alluvial & Lateritic Loam", "soil_texture_key": "sandy_loam",
        "typical_ph": [5.5, 6.5], "typical_oc_pct": 0.72, "drainage": "Moderate to rapid",
        "traditional_crops": ["rice", "finger_millet", "mango", "banana", "brinjal", "okra", "chilli"],
        "notes": "High-rainfall Kharif paddy belt with horticultural orchards on gentle slopes."
    },
    "Palghar": {
        "division": "konkan", "lat": 19.6967, "lon": 72.7699,
        "soil_type": "Coastal Sandy Loam & Lateritic Soil", "soil_texture_key": "sandy_loam",
        "typical_ph": [5.6, 6.6], "typical_oc_pct": 0.68, "drainage": "Good",
        "traditional_crops": ["rice", "finger_millet", "mango", "banana", "brinjal", "okra", "chilli", "tomato"],
        "notes": "Coastal humid belt supplying fresh vegetables, rice, and tropical fruits."
    },
    "Thane": {
        "division": "konkan", "lat": 19.2183, "lon": 72.9781,
        "soil_type": "Coastal Loam & Medium Lateritic Soil", "soil_texture_key": "sandy_loam",
        "typical_ph": [5.6, 6.7], "typical_oc_pct": 0.66, "drainage": "Good",
        "traditional_crops": ["rice", "finger_millet", "okra", "brinjal", "chilli", "banana", "mango"],
        "notes": "High-rainfall coastal district suited to paddy and short-duration vegetables."
    },
}


def season_of_month(month: int) -> str:
    if month in (6, 7, 8, 9, 10):
        return "kharif"
    elif month in (11, 12, 1, 2):
        return "rabi"
    else:
        return "zaid"


def fetch_district_weather(lat: float, lon: float, start_date="2021-01-01", end_date="2025-12-31") -> Dict[str, Any]:
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
        "timezone": "Asia/Kolkata",
    }
    resp = requests.get(url, params=params, timeout=25)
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
        s = season_of_month(month)
        # Group Rabi Nov-Dec into the next harvest year so each Rabi cycle is contiguous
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

    def _avg(lst):
        return round(sum(lst) / len(lst), 1) if lst else None

    annual_rain_dict = {str(y): round(v, 1) for y, v in sorted(rain_by_year.items())}
    annual_temp_dict = {str(y): _avg(v) for y, v in sorted(temp_by_year.items())}

    seasons_out = {}
    for s, st in season_stats.items():
        # Filter full Rabi seasons (ignore partial 2021 Jan-Feb and 2026 Nov-Dec)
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
        "years": [2021, 2022, 2023, 2024, 2025],
        "source": "Open-Meteo Historical Weather Archive (ERA5 Reanalysis, 2021-2025)",
        "annual_rainfall_avg_mm": round(sum(rain_by_year.values()) / max(1, len(rain_by_year)), 1),
        "annual_rainfall_by_year_mm": annual_rain_dict,
        "annual_temp_avg_c": _avg([v for vals in temp_by_year.values() for v in vals]),
        "annual_temp_by_year_c": annual_temp_dict,
        "seasons": seasons_out,
    }


def main():
    output = {
        "_disclaimer": (
            "Historical weather metrics come from Open-Meteo ERA5 Reanalysis Archive (2021-2025) "
            "for each Maharashtra district headquarters. Soil baselines and traditional crop lists "
            "are indicative regional references (verified: false) — confirm with your local KVK and soil testing lab."
        ),
        "state": "Maharashtra",
        "period": "2021-2025",
        "district_count": len(DISTRICTS),
        "districts": {},
    }

    total = len(DISTRICTS)
    for idx, (name, info) in enumerate(DISTRICTS.items(), start=1):
        print(f"[{idx}/{total}] Fetching 2021-2025 historical weather for {name} ({info['lat']}, {info['lon']})...", flush=True)
        try:
            weather = fetch_district_weather(info["lat"], info["lon"])
            print(f"    -> Avg rain: {weather['annual_rainfall_avg_mm']} mm/yr, Avg temp: {weather['annual_temp_avg_c']} °C", flush=True)
        except Exception as exc:
            print(f"    -> ERROR: {exc}", flush=True)
            weather = None

        output["districts"][name] = {
            **info,
            "verified": False,
            "historical_weather": weather,
        }
        time.sleep(0.25)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(output['districts'])} districts to {OUT_PATH}")


if __name__ == "__main__":
    main()
