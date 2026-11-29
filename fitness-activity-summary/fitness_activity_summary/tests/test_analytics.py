"""
test_analytics.py
-----------------
Unit tests for analytics calculations, insights generation, and report export.
"""

import os
import sys
import tempfile
import unittest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modules.analytics import calculate_summary, generate_fitness_insights  # noqa: E402
from modules.reports import export_report  # noqa: E402


class TestAnalyticsAndReports(unittest.TestCase):
    def setUp(self):
        self.sample_activities = [
            {
                "activity_id": "ACT-001",
                "date": "2026-11-18",
                "activity_type": "Walking",
                "duration_minutes": 40.0,
                "distance_km": 3.0,
                "steps": 4000,
                "calories": 180.0,
                "notes": "",
                "is_sample": False,
            },
            {
                "activity_id": "ACT-002",
                "date": "2026-11-18",
                "activity_type": "Yoga",
                "duration_minutes": 20.0,
                "distance_km": 0.0,
                "steps": 0,
                "calories": 60.0,
                "notes": "",
                "is_sample": False,
            },
            {
                "activity_id": "ACT-003",
                "date": "2026-11-19",
                "activity_type": "Walking",
                "duration_minutes": 30.0,
                "distance_km": 2.5,
                "steps": 3500,
                "calories": 140.0,
                "notes": "",
                "is_sample": False,
            },
            {
                "activity_id": "ACT-004",
                "date": "2026-11-20",
                "activity_type": "Cycling",
                "duration_minutes": 50.0,
                "distance_km": 12.0,
                "steps": 0,
                "calories": 380.0,
                "notes": "",
                "is_sample": False,
            },
        ]

    def test_summary_calculations(self):
        summary = calculate_summary(self.sample_activities)
        self.assertEqual(summary["total_activities"], 4)
        self.assertEqual(summary["total_distance_km"], 17.5)
        self.assertEqual(summary["total_walking_distance_km"], 5.5)
        self.assertEqual(summary["total_duration_minutes"], 140.0)
        self.assertEqual(summary["total_calories"], 760.0)
        self.assertEqual(summary["total_steps"], 7500)
        self.assertEqual(summary["avg_duration_minutes"], 35.0)
        self.assertEqual(summary["active_days_count"], 3)
        self.assertEqual(summary["avg_daily_steps"], 2500.0)
        self.assertEqual(summary["most_frequent_activity"], "Walking")
        self.assertEqual(summary["most_active_day"], "2026-11-18")

    def test_insights_and_empty_summary(self):
        empty_summary = calculate_summary([])
        self.assertEqual(empty_summary["total_activities"], 0)
        empty_insights = generate_fitness_insights([], empty_summary)
        self.assertTrue(len(empty_insights) >= 1)

        insights = generate_fitness_insights(self.sample_activities)
        self.assertTrue(any("Walking" in line for line in insights))

    def test_export_all_report_formats(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            for fmt in ("csv", "json", "markdown", "txt"):
                ok, path, preview = export_report(
                    self.sample_activities,
                    report_format=fmt,
                    output_dir=tmp_dir,
                )
                self.assertTrue(ok, f"Failed exporting {fmt}: {path}")
                self.assertTrue(os.path.exists(path))
                self.assertTrue(len(preview) > 0)


if __name__ == "__main__":
    unittest.main()
