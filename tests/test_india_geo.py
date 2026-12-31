import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.india_geo_engine import IndiaGeoEngine
from tools.location_analysis_engine import LocationAnalysisEngine


class TestIndiaGeo(unittest.TestCase):
    def setUp(self):
        self.geo = IndiaGeoEngine()
        self.loc = LocationAnalysisEngine()

    def test_full_india_lgd_database_populated(self):
        self.assertTrue(self.geo.available, "data/india_geo.db must exist")
        counts = self.geo.get_counts()
        self.assertEqual(counts["states"], 36)
        self.assertGreaterEqual(counts["districts"], 750)
        self.assertGreaterEqual(counts["subdistricts"], 6800)
        self.assertGreaterEqual(counts["villages"], 600000)
        self.assertGreaterEqual(counts["urban_bodies"], 4500)

    def test_maharashtra_first_and_cascading_hierarchy(self):
        states = self.geo.list_states()
        self.assertEqual(states[0]["name"], "Maharashtra")

        mh = self.geo.find_state_by_name("Maharashtra")
        dists = self.geo.list_districts(mh["code"])
        self.assertEqual(len(dists), 36)

        nsk = self.geo.find_district_by_name(mh["code"], "Nashik")
        tals = self.geo.list_subdistricts(nsk["code"])
        self.assertEqual(len(tals), 15)

        niphad = next(t for t in tals if t["name"].lower() == "niphad")
        vills = self.geo.list_villages(niphad["code"])
        self.assertGreater(len(vills), 100)

        ulbs = self.geo.list_urban_bodies(mh["code"])
        self.assertGreater(len(ulbs), 300)

    def test_maharashtra_renamed_district_aliases(self):
        for lgd_name, expected in [
            ("Aurangabad", "Chhatrapati Sambhajinagar"),
            ("Osmanabad", "Dharashiv"),
            ("Ahmednagar", "Ahilyanagar"),
        ]:
            resolved = self.geo.resolve_maharashtra_district_key(lgd_name)
            self.assertEqual(resolved, expected)
            self.assertIsNotNone(self.loc.get_district_profile(resolved))

    def test_other_indian_states_accessible(self):
        for st_name in ["Gujarat", "Karnataka", "Punjab", "Uttar Pradesh", "Tamil Nadu"]:
            s = self.geo.find_state_by_name(st_name)
            self.assertIsNotNone(s, f"Missing state {st_name}")
            dists = self.geo.list_districts(s["code"])
            self.assertGreater(len(dists), 5, f"No districts for {st_name}")


if __name__ == "__main__":
    unittest.main()
