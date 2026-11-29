"""
test_validation.py
------------------
Unit tests for input validation, error messages, and unusual-value warnings.
"""

import os
import sys
import unittest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modules.validation import validate_activity_input  # noqa: E402


class TestValidation(unittest.TestCase):
    def test_valid_walking_activity(self):
        raw = {
            "activity_id": "ACT-001",
            "date": "2026-11-20",
            "activity_type": "walking",
            "duration_minutes": "45",
            "distance_km": "3.5",
            "steps": "4800",
            "calories": "210",
            "notes": "Morning park walk",
        }
        result = validate_activity_input(raw)
        self.assertTrue(result["is_valid"])
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["cleaned_data"]["activity_type"], "Walking")
        self.assertEqual(result["cleaned_data"]["steps"], 4800)

    def test_optional_distance_and_steps_default_to_zero(self):
        raw = {
            "activity_id": "ACT-002",
            "date": "2026-11-20",
            "activity_type": "Yoga",
            "duration_minutes": "30",
            "distance_km": "",
            "steps": "",
            "calories": "95",
        }
        result = validate_activity_input(raw)
        self.assertTrue(result["is_valid"])
        self.assertEqual(result["cleaned_data"]["distance_km"], 0.0)
        self.assertEqual(result["cleaned_data"]["steps"], 0)

    def test_rejects_zero_and_negative_duration(self):
        zero_dur = {
            "activity_id": "ACT-003",
            "date": "2026-11-20",
            "activity_type": "Running",
            "duration_minutes": "0",
            "calories": "100",
        }
        neg_dur = {
            "activity_id": "ACT-004",
            "date": "2026-11-20",
            "activity_type": "Running",
            "duration_minutes": "-15",
            "calories": "100",
        }
        self.assertFalse(validate_activity_input(zero_dur)["is_valid"])
        self.assertFalse(validate_activity_input(neg_dur)["is_valid"])

    def test_rejects_letters_in_numerical_fields(self):
        raw = {
            "activity_id": "ACT-005",
            "date": "2026-11-20",
            "activity_type": "Gym",
            "duration_minutes": "forty",
            "distance_km": "abc",
            "steps": "xyz",
            "calories": "two_hundred",
        }
        result = validate_activity_input(raw)
        self.assertFalse(result["is_valid"])
        self.assertGreaterEqual(len(result["errors"]), 4)

    def test_rejects_invalid_date_and_blank_mandatory_fields(self):
        raw = {
            "activity_id": "",
            "date": "2026-02-30",
            "activity_type": "",
            "duration_minutes": "30",
            "calories": "",
        }
        result = validate_activity_input(raw)
        self.assertFalse(result["is_valid"])
        self.assertGreaterEqual(len(result["errors"]), 4)

    def test_unusual_high_values_trigger_warnings(self):
        raw = {
            "activity_id": "ACT-006",
            "date": "2026-11-20",
            "activity_type": "Walking",
            "duration_minutes": "720",
            "distance_km": "120",
            "steps": "150000",
            "calories": "6500",
        }
        result = validate_activity_input(raw)
        self.assertTrue(result["is_valid"])
        self.assertEqual(len(result["warnings"]), 4)


if __name__ == "__main__":
    unittest.main()
