#!/usr/bin/env python3
"""
Disease Risk Engine (Rule-based Microclimate Evaluation)
Evaluates ESP32 weather/soil telemetry history (temperature, humidity, hours)
against epidemiological disease risk rules in data/diseases.json.
"""

import json
import os
import sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class DiseaseRiskEngine:
    def __init__(self, diseases_path=None):
        if diseases_path is None:
            diseases_path = os.path.join(DATA_DIR, "diseases.json")
        with open(diseases_path, "r", encoding="utf-8") as f:
            self.disease_db = json.load(f)

    def evaluate_risk(self, crop_id: str, telemetry_history: list) -> list:
        """
        telemetry_history: list of dicts, each with:
          - 'temperature_c': float
          - 'relative_humidity_pct': float
          - 'timestamp_iso': str (assumed 1 hr intervals or hourly averages)
        Returns list of active disease risk warnings.
        """
        crop_id = crop_id.lower().strip()
        warnings = []

        # Find diseases for this crop
        crop_diseases = [d for d in self.disease_db.get("diseases", []) if d.get("crop_id") == crop_id]
        if not crop_diseases:
            return warnings

        for disease in crop_diseases:
            risk_rule = disease.get("risk_rule")
            if not risk_rule:
                continue

            t_min = risk_rule.get("temp_min_c", 0.0)
            t_max = risk_rule.get("temp_max_c", 100.0)
            h_min = risk_rule.get("humidity_min_pct", 80.0)
            req_hours = risk_rule.get("consecutive_hours", 24)

            # Check consecutive hours matching condition in telemetry
            consecutive_hours = 0
            max_consecutive_hours = 0

            for entry in telemetry_history:
                temp = entry.get("temperature_c", 0.0)
                hum = entry.get("relative_humidity_pct", 0.0)

                if (t_min <= temp <= t_max) and (hum >= h_min):
                    consecutive_hours += 1
                    if consecutive_hours > max_consecutive_hours:
                        max_consecutive_hours = consecutive_hours
                else:
                    consecutive_hours = 0

            if max_consecutive_hours >= req_hours:
                warnings.append({
                    "disease_id": disease.get("id"),
                    "disease_name": disease.get("name"),
                    "risk_level": "HIGH",
                    "reason": f"Weather conditions ({max_consecutive_hours} hrs between {t_min}°C-{t_max}°C and >={h_min}% RH) favor {disease.get('name')}.",
                    "preventive_action": disease.get("organic_treatment") or disease.get("prevention"),
                    "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
                })

        return warnings
