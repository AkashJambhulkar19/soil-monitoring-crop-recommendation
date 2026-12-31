#!/usr/bin/env python3
"""
Fast SQLite-backed India Geographical Hierarchy Engine (Official LGD data).
Supports all 36 States/UTs, 763 Districts, 6,921 Sub-Districts/Talukas,
662,269 Villages, and 4,814 Urban Local Bodies (Cities & Towns).

Also provides OpenStreetMap Nominatim geocoding (forward & reverse) so users
can pinpoint exact villages/plots or decode live browser GPS coordinates.
"""

import os
import sqlite3
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import requests

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DB_PATH = os.path.join(DATA_DIR, "india_geo.db")

# LGD historical name aliases -> current Maharashtra weather profile names
MAHARASHTRA_NAME_ALIASES = {
    "aurangabad": "Chhatrapati Sambhajinagar",
    "chhatrapati sambhajinagar": "Chhatrapati Sambhajinagar",
    "osmanabad": "Dharashiv",
    "dharashiv": "Dharashiv",
    "ahmadnagar": "Ahilyanagar",
    "ahmednagar": "Ahilyanagar",
    "ahilyanagar": "Ahilyanagar",
    "bid": "Beed",
    "beed": "Beed",
    "raigarh": "Raigad",
    "raigad": "Raigad",
    "buldana": "Buldhana",
    "buldhana": "Buldhana",
    "gondiya": "Gondia",
    "gondia": "Gondia",
}

NOMINATIM_HEADERS = {"User-Agent": "KrishiMitra-SmartSoilAdvisory/1.0 (educational project)"}


class IndiaGeoEngine:
    def __init__(self, db_path: Optional[str] = None, auto_build: bool = True):
        self.db_path = db_path or DB_PATH
        if auto_build and not os.path.exists(self.db_path):
            self._auto_build_if_sources_present()
        self.available = os.path.exists(self.db_path)

    def _auto_build_if_sources_present(self):
        """
        On fresh cloud deployments (e.g., Streamlit Community Cloud) where the
        55 MB generated SQLite DB is gitignored, automatically extract the
        compressed 12 MB official LGD village archive and build india_geo.db once.
        """
        lgd_dir = os.path.join(DATA_DIR, "india_lgd")
        zip_path = os.path.join(lgd_dir, "4-village.csv.zip")
        csv_path = os.path.join(lgd_dir, "4-village.csv")
        if not os.path.exists(zip_path):
            return
        try:
            if not os.path.exists(csv_path):
                with zipfile.ZipFile(zip_path, "r") as zf:
                    for member in zf.namelist():
                        if member.endswith("4-village.csv") and "__MACOSX" not in member:
                            zf.extract(member, lgd_dir)
                            break
            from tools.build_india_geo_db import build_db
            build_db()
        except Exception:
            pass

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def get_counts(self) -> Dict[str, int]:
        if not self.available:
            return {"states": 0, "districts": 0, "subdistricts": 0, "villages": 0, "urban_bodies": 0}
        with self._conn() as conn:
            return {
                t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("states", "districts", "subdistricts", "villages", "urban_bodies")
            }

    def list_states(self) -> List[Dict[str, Any]]:
        if not self.available:
            return []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT state_code, state_name, state_or_ut FROM states "
                "ORDER BY CASE WHEN LOWER(state_name) = 'maharashtra' THEN 0 ELSE 1 END, state_name"
            ).fetchall()
        return [{"code": r[0], "name": r[1], "type": r[2]} for r in rows]

    def list_districts(self, state_code: int) -> List[Dict[str, Any]]:
        if not self.available:
            return []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT district_code, district_name FROM districts WHERE state_code = ? ORDER BY district_name",
                (int(state_code),),
            ).fetchall()
        return [{"code": r[0], "name": r[1]} for r in rows]

    def list_subdistricts(self, district_code: int) -> List[Dict[str, Any]]:
        if not self.available:
            return []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT subdistrict_code, subdistrict_name FROM subdistricts WHERE district_code = ? ORDER BY subdistrict_name",
                (int(district_code),),
            ).fetchall()
        return [{"code": r[0], "name": r[1]} for r in rows]

    def list_villages(self, subdistrict_code: int, limit: int = 1000) -> List[Dict[str, Any]]:
        if not self.available:
            return []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT village_code, village_name, village_local_name FROM villages "
                "WHERE subdistrict_code = ? ORDER BY village_name LIMIT ?",
                (int(subdistrict_code), int(limit)),
            ).fetchall()
        return [{"code": r[0], "name": r[1], "local_name": r[2]} for r in rows]

    def list_urban_bodies(self, state_code: int) -> List[Dict[str, Any]]:
        if not self.available:
            return []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT ulb_code, ulb_name, ulb_local_name, type_code FROM urban_bodies "
                "WHERE state_code = ? ORDER BY ulb_name",
                (int(state_code),),
            ).fetchall()
        return [{"code": r[0], "name": r[1], "local_name": r[2], "type_code": r[3]} for r in rows]

    @staticmethod
    def resolve_maharashtra_district_key(district_name: str) -> str:
        clean = (district_name or "").strip()
        return MAHARASHTRA_NAME_ALIASES.get(clean.lower(), clean)

    def find_state_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        if not self.available or not name:
            return None
        target = name.strip().lower()
        for s in self.list_states():
            if s["name"].lower() == target or target in s["name"].lower():
                return s
        return None

    def find_district_by_name(self, state_code: int, name: str) -> Optional[Dict[str, Any]]:
        if not self.available or not name:
            return None
        target = name.strip().lower()
        candidates = {target}
        # Handle MH renamed districts both ways
        for old_n, new_n in MAHARASHTRA_NAME_ALIASES.items():
            if target == old_n or target == new_n.lower():
                candidates.add(old_n)
                candidates.add(new_n.lower())
        dists = self.list_districts(state_code)
        for d in dists:
            if d["name"].lower() in candidates:
                return d
        for d in dists:
            if any(c in d["name"].lower() for c in candidates):
                return d
        return None

    @staticmethod
    def geocode_place(query: str, timeout: int = 10) -> Optional[Tuple[float, float, str]]:
        """
        Forward-geocodes an Indian village/town/taluka/district via OpenStreetMap Nominatim.
        Returns (lat, lon, display_name) or None.
        """
        try:
            r = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": f"{query}, India", "format": "json", "limit": 1, "countrycodes": "in"},
                headers=NOMINATIM_HEADERS,
                timeout=timeout,
            )
            if r.status_code == 200 and r.json():
                hit = r.json()[0]
                return (float(hit["lat"]), float(hit["lon"]), hit.get("display_name", query))
        except Exception:
            return None
        return None

    @staticmethod
    def reverse_geocode(lat: float, lon: float, timeout: int = 10) -> Optional[Dict[str, str]]:
        """
        Reverse-geocodes exact GPS coordinates to State, District, Taluka/Sub-district, Village/Town.
        """
        try:
            r = requests.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={"lat": lat, "lon": lon, "format": "json", "zoom": 14, "addressdetails": 1},
                headers=NOMINATIM_HEADERS,
                timeout=timeout,
            )
            if r.status_code == 200:
                data = r.json()
                addr = data.get("address", {})
                return {
                    "display_name": data.get("display_name", ""),
                    "state": addr.get("state", ""),
                    "district": addr.get("state_district") or addr.get("county") or "",
                    "subdistrict": addr.get("subdistrict") or addr.get("city_district") or addr.get("town") or "",
                    "village": addr.get("village") or addr.get("hamlet") or addr.get("suburb") or addr.get("town") or addr.get("city") or "",
                    "postcode": addr.get("postcode", ""),
                }
        except Exception:
            return None
        return None
