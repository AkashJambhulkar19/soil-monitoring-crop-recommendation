#!/usr/bin/env python3
"""
Lightweight local farm registry for storing and sorting registered customer
land profiles (fixed location, district, soil type, irrigation, and area).
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
REGISTRY_PATH = os.path.join(DATA_DIR, "registered_farms.json")


def load_registered_farms(path: Optional[str] = None) -> List[Dict[str, Any]]:
    fpath = path or REGISTRY_PATH
    if not os.path.exists(fpath):
        return []
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("farms", []) if isinstance(data, dict) else []
    except Exception:
        return []


def save_registered_farm(profile: Dict[str, Any], path: Optional[str] = None) -> Dict[str, Any]:
    """
    Saves or updates a customer farm profile using farm_id (or name+district+gat_no key).
    """
    fpath = path or REGISTRY_PATH
    farms = load_registered_farms(fpath)

    farm_key = (profile.get("farm_id") or "").strip()
    if not farm_key:
        name_slug = (profile.get("name", "farmer").strip().lower().replace(" ", "_"))[:20]
        dist_slug = (profile.get("district", "mh").strip().lower().replace(" ", "_"))[:16]
        gat_slug = (profile.get("gat_no", "plot").strip().lower().replace("/", "-").replace(" ", ""))[:16] or "plot"
        farm_key = f"{name_slug}_{dist_slug}_{gat_slug}"

    record = dict(profile)
    record["farm_id"] = farm_key
    record["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    # Do not store giant live weather arrays inside registry
    record.pop("live_weather_override", None)

    updated = False
    for idx, existing in enumerate(farms):
        if existing.get("farm_id") == farm_key:
            farms[idx] = record
            updated = True
            break
    if not updated:
        farms.append(record)

    os.makedirs(os.path.dirname(fpath), exist_ok=True)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(
            {
                "_note": "Local registered customer land profiles (used for sorting and fixed location-aware analysis). No phone/OTP stored.",
                "farms": farms,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    return record
