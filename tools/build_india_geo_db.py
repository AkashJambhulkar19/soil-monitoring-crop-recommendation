#!/usr/bin/env python3
"""
Builds an indexed SQLite database (data/india_geo.db) from the official
Local Government Directory (LGD) CSV exports in data/india_lgd/.

Tables:
  - states(state_code, state_name, state_or_ut)
  - districts(district_code, state_code, state_name, district_name)
  - subdistricts(subdistrict_code, state_code, district_code, subdistrict_name)
  - villages(village_code, state_code, district_code, subdistrict_code, village_name, village_local_name, status)
  - urban_bodies(ulb_code, state_code, ulb_name, ulb_local_name, type_code)
"""

import csv
import os
import shutil
import sqlite3

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LGD_DIR = os.path.join(BASE_DIR, "data", "india_lgd")
DB_PATH = os.path.join(BASE_DIR, "data", "india_geo.db")


def clean_title(s: str) -> str:
    s = (s or "").strip()
    if s.isupper():
        return s.title()
    return s


def build_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = OFF")
    cur.execute("PRAGMA synchronous = OFF")

    cur.executescript(
        """
        CREATE TABLE states (
            state_code INTEGER PRIMARY KEY,
            state_name TEXT NOT NULL,
            state_or_ut TEXT
        );
        CREATE TABLE districts (
            district_code INTEGER PRIMARY KEY,
            state_code INTEGER NOT NULL,
            district_name TEXT NOT NULL
        );
        CREATE TABLE subdistricts (
            subdistrict_code INTEGER PRIMARY KEY,
            state_code INTEGER NOT NULL,
            district_code INTEGER NOT NULL,
            subdistrict_name TEXT NOT NULL
        );
        CREATE TABLE villages (
            village_code INTEGER PRIMARY KEY,
            state_code INTEGER NOT NULL,
            district_code INTEGER NOT NULL,
            subdistrict_code INTEGER NOT NULL,
            village_name TEXT NOT NULL,
            village_local_name TEXT,
            status TEXT
        );
        CREATE TABLE urban_bodies (
            ulb_code INTEGER PRIMARY KEY,
            state_code INTEGER NOT NULL,
            ulb_name TEXT NOT NULL,
            ulb_local_name TEXT,
            type_code TEXT
        );
        """
    )

    # 1. States (36)
    with open(os.path.join(LGD_DIR, "1-state.csv"), "r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        rows = []
        for row in r:
            if len(row) < 8 or not row[1].strip().isdigit():
                continue
            rows.append((int(row[1]), clean_title(row[3]), row[7].strip()))
        cur.executemany("INSERT OR REPLACE INTO states VALUES (?, ?, ?)", rows)
    print(f"Loaded {len(rows):,} states/UTs")

    # 2. Districts (763)
    with open(os.path.join(LGD_DIR, "2-district.csv"), "r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        rows = []
        for row in r:
            if len(row) < 4 or not row[0].strip().isdigit() or not row[2].strip().isdigit():
                continue
            rows.append((int(row[2]), int(row[0]), clean_title(row[3])))
        cur.executemany("INSERT OR REPLACE INTO districts VALUES (?, ?, ?)", rows)
    print(f"Loaded {len(rows):,} districts")

    # 3. Sub-districts / Talukas / Tehsils (6,921)
    with open(os.path.join(LGD_DIR, "3-subdistrict.csv"), "r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        rows = []
        for row in r:
            if len(row) < 8 or not row[1].strip().isdigit() or not row[3].strip().isdigit() or not row[5].strip().isdigit():
                continue
            rows.append((int(row[5]), int(row[1]), int(row[3]), clean_title(row[7])))
        cur.executemany("INSERT OR REPLACE INTO subdistricts VALUES (?, ?, ?, ?)", rows)
    print(f"Loaded {len(rows):,} sub-districts / talukas")

    # 4. Villages (662,269) — batch insert
    with open(os.path.join(LGD_DIR, "4-village.csv"), "r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        batch = []
        total_v = 0
        for row in r:
            if len(row) < 13:
                continue
            d_code, sd_code, v_code, s_code = row[1].strip(), row[3].strip(), row[5].strip(), row[12].strip()
            if not (d_code.isdigit() and sd_code.isdigit() and v_code.isdigit() and s_code.isdigit()):
                continue
            batch.append((int(v_code), int(s_code), int(d_code), int(sd_code), row[7].strip(), row[8].strip(), row[9].strip()))
            if len(batch) >= 20000:
                cur.executemany("INSERT OR REPLACE INTO villages VALUES (?, ?, ?, ?, ?, ?, ?)", batch)
                total_v += len(batch)
                batch.clear()
        if batch:
            cur.executemany("INSERT OR REPLACE INTO villages VALUES (?, ?, ?, ?, ?, ?, ?)", batch)
            total_v += len(batch)
    print(f"Loaded {total_v:,} villages")

    # 5. Urban Local Bodies / Cities & Towns (4,814)
    with open(os.path.join(LGD_DIR, "urban-local-body.csv"), "r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        rows = []
        for row in r:
            if len(row) < 8 or not row[1].strip().isdigit() or not row[7].strip().isdigit():
                continue
            rows.append((int(row[1]), int(row[7]), clean_title(row[3]), row[4].strip(), row[5].strip()))
        cur.executemany("INSERT OR REPLACE INTO urban_bodies VALUES (?, ?, ?, ?, ?)", rows)
    print(f"Loaded {len(rows):,} cities / towns / urban local bodies")

    print("Creating indexes for <5ms cascading lookups...")
    cur.executescript(
        """
        CREATE INDEX idx_dist_state ON districts(state_code, district_name);
        CREATE INDEX idx_subdist_dist ON subdistricts(district_code, subdistrict_name);
        CREATE INDEX idx_subdist_state ON subdistricts(state_code);
        CREATE INDEX idx_vill_subdist ON villages(subdistrict_code, village_name);
        CREATE INDEX idx_vill_dist ON villages(district_code);
        CREATE INDEX idx_ulb_state ON urban_bodies(state_code, ulb_name);
        """
    )

    conn.commit()
    conn.close()

    # Remove __MACOSX extraction junk if present
    macosx_dir = os.path.join(LGD_DIR, "__MACOSX")
    if os.path.isdir(macosx_dir):
        shutil.rmtree(macosx_dir, ignore_errors=True)

    size_mb = os.path.getsize(DB_PATH) / (1024 * 1024)
    print(f"SUCCESS: Built {DB_PATH} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    build_db()
