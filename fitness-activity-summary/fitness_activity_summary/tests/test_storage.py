"""
test_storage.py
---------------
Unit tests for CSV/JSON saving, loading, duplicate ID prevention,
corrupted file recovery, and CSV import.
"""

import os
import sys
import tempfile
import unittest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modules.activity import (  # noqa: E402
    add_activity,
    delete_activity,
    import_activities_from_csv,
    search_activity,
)
from modules.storage import load_activities  # noqa: E402


class TestStorageAndActivityManagement(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = os.path.join(self.temp_dir.name, "activities.csv")
        self.json_path = os.path.join(self.temp_dir.name, "activities.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_save_reload_and_delete(self):
        activities = []
        raw = {
            "activity_id": "ACT-101",
            "date": "2026-11-21",
            "activity_type": "Walking",
            "duration_minutes": "40",
            "distance_km": "3.1",
            "steps": "4300",
            "calories": "180",
            "notes": "Test walk",
        }
        ok, msg, _, added = add_activity(
            activities, raw, csv_path=self.csv_path, json_path=self.json_path
        )
        self.assertTrue(ok, msg)
        self.assertEqual(len(activities), 1)
        self.assertEqual(added["activity_id"], "ACT-101")

        # Duplicate ID must be rejected
        dup_ok, dup_msg, _, _ = add_activity(
            activities, raw, csv_path=self.csv_path, json_path=self.json_path
        )
        self.assertFalse(dup_ok)
        self.assertIn("Duplicate", dup_msg)

        # Reload from disk (simulates restarting application)
        reloaded, _ = load_activities(csv_path=self.csv_path, json_path=self.json_path)
        self.assertEqual(len(reloaded), 1)
        self.assertEqual(reloaded[0]["activity_id"], "ACT-101")

        # Delete record and verify persistence
        del_ok, _ = delete_activity(
            reloaded, "ACT-101", csv_path=self.csv_path, json_path=self.json_path
        )
        self.assertTrue(del_ok)
        after_delete, _ = load_activities(csv_path=self.csv_path, json_path=self.json_path)
        self.assertEqual(len(after_delete), 0)

    def test_corrupted_json_recovers_from_csv(self):
        activities = []
        raw = {
            "activity_id": "ACT-202",
            "date": "2026-11-22",
            "activity_type": "Running",
            "duration_minutes": "30",
            "distance_km": "5.0",
            "steps": "6000",
            "calories": "340",
        }
        ok, _, _, _ = add_activity(
            activities, raw, csv_path=self.csv_path, json_path=self.json_path
        )
        self.assertTrue(ok)

        # Corrupt the JSON file intentionally
        with open(self.json_path, "w", encoding="utf-8") as file:
            file.write("{ this is broken json !!!")

        recovered, warnings = load_activities(csv_path=self.csv_path, json_path=self.json_path)
        self.assertEqual(len(recovered), 1)
        self.assertEqual(recovered[0]["activity_id"], "ACT-202")
        self.assertTrue(any("Recovered" in w or "Corrupted" in w for w in warnings))

    def test_search_and_csv_import(self):
        import_csv = os.path.join(self.temp_dir.name, "import.csv")
        with open(import_csv, "w", encoding="utf-8", newline="") as file:
            file.write(
                "activity_id,date,activity_type,duration_minutes,distance_km,steps,calories,notes\n"
                "IMP-001,2026-11-10,Walking,45,3.5,5000,200,Good row\n"
                "IMP-002,2026-11-11,Cycling,60,15.0,0,420,Good cycling\n"
                "IMP-BAD,2026-11-12,Running,-10,2.0,3000,150,Negative duration\n"
                "IMP-001,2026-11-13,Yoga,30,0,0,100,Duplicate ID\n"
            )

        activities = []
        result = import_activities_from_csv(
            import_csv, activities, csv_path=self.csv_path, json_path=self.json_path
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["imported_count"], 2)
        self.assertEqual(len(result["rejected_rows"]), 2)

        cycling_matches = search_activity(activities, activity_type="Cycling")
        self.assertEqual(len(cycling_matches), 1)
        self.assertEqual(cycling_matches[0]["activity_id"], "IMP-002")


if __name__ == "__main__":
    unittest.main()
