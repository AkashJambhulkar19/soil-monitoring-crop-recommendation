import unittest
import os
import sys

# Ensure tools and ml are importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from tools.disease_diagnostic_engine import DiseaseDiagnosticEngine
from tools.disease_risk_engine import DiseaseRiskEngine

class TestDiseaseDetection(unittest.TestCase):
    """
    Test suite for Phase 8: Plant Disease Detection (F8)
    Verifies:
    1. Gating logic for unsupported crops (Wheat & Rice).
    2. Confidence threshold enforcement (< 0.60 suppresses treatments & displays KVK warning).
    3. Correct treatment lookup with 'verified: false' and mandatory disclaimers.
    4. Rule-based microclimate disease risk alerting from telemetry history.
    """

    def setUp(self):
        self.diag_engine = DiseaseDiagnosticEngine()
        self.risk_engine = DiseaseRiskEngine()

    def test_gating_unsupported_crop_wheat_rice(self):
        """
        Acceptance Check: Scanning leaves for Wheat or Rice must be gated,
        returning an informative KVK referral and disabling treatments.
        """
        res_wheat = self.diag_engine.diagnose_crop_leaf("wheat", simulated_class="Wheat_rust", simulated_confidence=0.95)
        self.assertFalse(res_wheat["supported"])
        self.assertEqual(res_wheat["status"], "UNSUPPORTED_CROP")
        self.assertIn("not supported for Wheat", res_wheat["message"])
        self.assertIn("Advisory only. Confirm with your local KVK", res_wheat["disclaimer"])

        res_rice = self.diag_engine.diagnose_crop_leaf("rice", simulated_class="Rice_blast", simulated_confidence=0.95)
        self.assertFalse(res_rice["supported"])
        self.assertEqual(res_rice["status"], "UNSUPPORTED_CROP")

    def test_confidence_threshold_suppresses_treatment(self):
        """
        Acceptance Check: When confidence < 0.60, the system must suppress
        treatment recommendations and display 'Unsure, consult your local KVK'.
        """
        # Low confidence test (e.g. 0.52 < 0.60)
        res_low = self.diag_engine.diagnose_crop_leaf("tomato", simulated_class="Tomato___Early_blight", simulated_confidence=0.52)
        self.assertTrue(res_low["supported"])
        self.assertEqual(res_low["status"], "LOW_CONFIDENCE")
        self.assertTrue(res_low["suppress_treatments"])
        self.assertIn("Unsure, consult your local KVK", res_low["message"])
        self.assertNotIn("organic_treatment", res_low)

        # High confidence test (e.g. 0.88 >= 0.60)
        res_high = self.diag_engine.diagnose_crop_leaf("tomato", simulated_class="Tomato___Early_blight", simulated_confidence=0.88)
        self.assertEqual(res_high["status"], "DIAGNOSED")
        self.assertFalse(res_high["suppress_treatments"])
        self.assertIn("organic_treatment", res_high)
        self.assertIn("chemical_treatment", res_high)
        self.assertFalse(res_high["verified"])  # Must be marked unverified
        self.assertIn("Advisory only", res_high["disclaimer"])

    def test_rule_based_microclimate_risk_alert(self):
        """
        Acceptance Check: When temperature is between 22-30C and humidity >= 80%
        for >= 24 consecutive hours, early blight risk is triggered for tomato.
        """
        # Simulate 26 hours of humid warm weather
        humid_weather = [
            {"temperature_c": 25.0, "relative_humidity_pct": 85.0} for _ in range(26)
        ]
        warnings = self.risk_engine.evaluate_risk("tomato", humid_weather)
        self.assertTrue(len(warnings) > 0)
        early_blight_warn = next((w for w in warnings if "early_blight" in w["disease_id"]), None)
        self.assertIsNotNone(early_blight_warn)
        self.assertEqual(early_blight_warn["risk_level"], "HIGH")
        self.assertIn("Advisory only", early_blight_warn["disclaimer"])

        # Test dry weather condition (RH 40%) - no alert should trigger
        dry_weather = [
            {"temperature_c": 25.0, "relative_humidity_pct": 40.0} for _ in range(30)
        ]
        no_warnings = self.risk_engine.evaluate_risk("tomato", dry_weather)
        self.assertEqual(len(no_warnings), 0)

if __name__ == "__main__":
    unittest.main()
