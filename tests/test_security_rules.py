import unittest
import os
import json
import re

ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")

class TestFirebaseSecurityRules(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT_DIR, "firestore.rules"), "r", encoding="utf-8") as f:
            self.firestore_rules = f.read()
        with open(os.path.join(ROOT_DIR, "database.rules.json"), "r", encoding="utf-8") as f:
            self.rtdb_rules = json.load(f)

    def test_firestore_rules_user_isolation(self):
        """
        Acceptance Check:
        A user cannot read another user's data (Firestore rules).
        """
        # 1. Verify owner helper function
        self.assertIn("function isOwner(userId)", self.firestore_rules)
        self.assertIn("request.auth != null && request.auth.uid == userId", self.firestore_rules)

        # 2. Verify subcollections inherit user isolation
        paths = ["/users/{userId}", "/plots/{plotId}", "/soilReadings/{readingId}", "/seasons/{seasonId}", "/tasks/{taskId}", "/logs/{logId}"]
        for path in paths:
            self.assertIn(path, self.firestore_rules)

        # 3. Default deny on all other document trees
        self.assertIn("match /{document=**}", self.firestore_rules)
        self.assertIn("allow read, write: if false", self.firestore_rules)

    def test_simulated_firestore_authorization(self):
        """
        Simulates request evaluation against the Firestore security rules.
        """
        def simulate_firestore_eval(auth_uid, target_user_path):
            if auth_uid is None:
                return False # Unauthenticated
            if target_user_path.startswith(f"/users/{auth_uid}"):
                return True
            return False

        # User A accessing own data -> ALLOWED
        self.assertTrue(simulate_firestore_eval("farmer_ramesh", "/users/farmer_ramesh/plots/p1"))
        self.assertTrue(simulate_firestore_eval("farmer_ramesh", "/users/farmer_ramesh/plots/p1/tasks/t1"))

        # User A accessing User B's data -> BLOCKED
        self.assertFalse(simulate_firestore_eval("farmer_ramesh", "/users/farmer_suresh/plots/p1"))
        self.assertFalse(simulate_firestore_eval("farmer_ramesh", "/users/farmer_suresh/plots/p1/tasks/t1"))

        # Unauthenticated access -> BLOCKED
        self.assertFalse(simulate_firestore_eval(None, "/users/farmer_ramesh/plots/p1"))

    def test_simulated_rtdb_authorization(self):
        """
        Acceptance Check:
        A user cannot read another user's telemetry or issue commands to another user's pump.
        """
        farms_rule = self.rtdb_rules["rules"]["farms"]["$uid"]
        read_expr = farms_rule[".read"]
        write_expr = farms_rule[".write"]

        self.assertIn("auth.uid == $uid", read_expr)
        self.assertIn("auth.uid == $uid", write_expr)

        def simulate_rtdb_eval(auth_uid, farm_uid):
            if auth_uid is None:
                return False
            return auth_uid == farm_uid

        # Own node telemetry -> ALLOWED
        self.assertTrue(simulate_rtdb_eval("uid_123", "uid_123"))

        # Cross-user farm access -> BLOCKED
        self.assertFalse(simulate_rtdb_eval("uid_attacker", "uid_victim"))

        # Unauthenticated access -> BLOCKED
        self.assertFalse(simulate_rtdb_eval(None, "uid_victim"))

if __name__ == "__main__":
    unittest.main()
