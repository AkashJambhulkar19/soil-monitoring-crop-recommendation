#!/usr/bin/env python3
"""
Plant Disease Diagnostic Engine
Handles:
1. Crop gating (Supported: tomato, potato, maize, soybean. Unsupported: wheat, rice).
2. TFLite model output parsing & confidence thresholding (cutoff at 0.60).
3. Retrieval of verified: false treatments and mandatory disclaimers.
"""

import json
import os
import sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class DiseaseDiagnosticEngine:
    def __init__(self, diseases_path=None):
        if diseases_path is None:
            diseases_path = os.path.join(DATA_DIR, "diseases.json")
        with open(diseases_path, "r", encoding="utf-8") as f:
            self.disease_db = json.load(f)
        self.confidence_threshold = self.disease_db.get("confidence_threshold", 0.60)
        self.supported_crops = self.disease_db.get("supported_crop_ids", ["tomato", "potato", "maize", "soybean"])
        self.unsupported_crops = self.disease_db.get("unsupported_crop_ids", ["wheat", "rice"])

    def diagnose_crop_leaf(self, crop_id: str, simulated_class: str = None, simulated_confidence: float = 0.85):
        """
        Diagnoses crop leaf given crop_id and classifier output.
        Enforces crop gating and confidence threshold.
        """
        crop_id = crop_id.lower().strip()

        # 1. Crop Gating Check
        if crop_id in self.unsupported_crops or crop_id not in self.supported_crops:
            return {
                "supported": False,
                "crop_id": crop_id,
                "status": "UNSUPPORTED_CROP",
                "message": f"Leaf vision diagnostics are not supported for {crop_id.title()} in PlantVillage. Please consult your local KVK / agricultural extension officer.",
                "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
            }

        # 2. Confidence Threshold Check
        if simulated_confidence < self.confidence_threshold:
            return {
                "supported": True,
                "crop_id": crop_id,
                "status": "LOW_CONFIDENCE",
                "confidence": simulated_confidence,
                "threshold": self.confidence_threshold,
                "message": "Unsure, consult your local KVK.",
                "suppress_treatments": True,
                "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
            }

        # 3. Healthy leaf check
        class_str = (simulated_class or "").strip()
        if not class_str:
            return {
                "supported": True,
                "crop_id": crop_id,
                "status": "LOW_CONFIDENCE",
                "confidence": 0.0,
                "threshold": self.confidence_threshold,
                "message": "Unsure, consult your local KVK. No valid disease class provided.",
                "suppress_treatments": True,
                "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
            }

        if "healthy" in class_str.lower():
            return {
                "supported": True,
                "crop_id": crop_id,
                "status": "HEALTHY",
                "confidence": simulated_confidence,
                "message": "Leaf appears healthy. Continue normal crop calendar care and routine monitoring.",
                "suppress_treatments": True,
                "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
            }

        # 4. Disease Lookup
        # Map class name (e.g., Tomato___Early_blight) to disease database
        class_lower = class_str.lower()
        matched_disease = None
        for disease in self.disease_db.get("diseases", []):
            d_id = disease.get("id", "").lower()
            d_name_slug = disease.get("name", "").lower().replace(" ", "_")
            short_id = d_id.replace(crop_id + "_", "", 1) if d_id.startswith(crop_id + "_") else d_id
            if disease.get("crop_id") == crop_id and (
                d_id in class_lower or
                d_name_slug in class_lower or
                (short_id and class_lower.endswith(short_id))
            ):
                matched_disease = disease
                break

        if not matched_disease:
            return {
                "supported": True,
                "crop_id": crop_id,
                "status": "UNRECOGNIZED_CLASS",
                "confidence": simulated_confidence,
                "threshold": self.confidence_threshold,
                "message": f"Condition '{class_str}' is not in our verified database for {crop_id.title()}. Consult your local KVK.",
                "suppress_treatments": True,
                "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
            }

        return {
            "supported": True,
            "crop_id": crop_id,
            "status": "DIAGNOSED",
            "confidence": simulated_confidence,
            "threshold": self.confidence_threshold,
            "disease_id": matched_disease.get("id", "unknown"),
            "disease_name": matched_disease.get("name", class_str),
            "pathogen": matched_disease.get("pathogen", "Pathogen details pending"),
            "verified": matched_disease.get("verified", False),
            "source": matched_disease.get("source", "ICAR Extension"),
            "symptoms": matched_disease.get("symptoms", ""),
            "organic_treatment": matched_disease.get("organic_treatment", ""),
            "chemical_treatment": matched_disease.get("chemical_treatment", ""),
            "prevention": matched_disease.get("prevention", ""),
            "suppress_treatments": False,
            "disclaimer": "Advisory only. Confirm with your local KVK / plant pathology expert."
        }
