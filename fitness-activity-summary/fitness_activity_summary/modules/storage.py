"""
storage.py
----------
Handles reading and writing activity records to CSV and JSON files.
Automatically creates folders/files when missing and handles corrupted files safely.
"""

import csv
import json
import os

from modules.validation import validate_activity_input

# Base project folder (fitness_activity_summary/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

DEFAULT_CSV_PATH = os.path.join(DATA_DIR, "activities.csv")
DEFAULT_JSON_PATH = os.path.join(DATA_DIR, "activities.json")
SAMPLE_CSV_PATH = os.path.join(DATA_DIR, "sample_data.csv")

CSV_FIELDNAMES = [
    "activity_id",
    "date",
    "activity_type",
    "duration_minutes",
    "distance_km",
    "steps",
    "calories",
    "notes",
    "is_sample",
]


def ensure_directories(csv_path=DEFAULT_CSV_PATH, json_path=DEFAULT_JSON_PATH):
    """Make sure data, charts, and reports folders exist."""
    for folder in (DATA_DIR, CHARTS_DIR, REPORTS_DIR):
        os.makedirs(folder, exist_ok=True)

    for path in (csv_path, json_path):
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)


def save_to_csv(activities, csv_path=DEFAULT_CSV_PATH):
    """
    Save all activity dictionaries to a CSV file.
    Returns (success, message).
    """
    ensure_directories(csv_path=csv_path)
    try:
        with open(csv_path, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            for item in activities:
                row = {
                    "activity_id": item.get("activity_id", ""),
                    "date": item.get("date", ""),
                    "activity_type": item.get("activity_type", ""),
                    "duration_minutes": item.get("duration_minutes", 0.0),
                    "distance_km": item.get("distance_km", 0.0),
                    "steps": item.get("steps", 0),
                    "calories": item.get("calories", 0.0),
                    "notes": item.get("notes", ""),
                    "is_sample": bool(item.get("is_sample", False)),
                }
                writer.writerow(row)
        return True, f"Saved {len(activities)} records to CSV."
    except OSError as error:
        return False, f"Could not write CSV file '{csv_path}': {error}"


def save_to_json(activities, json_path=DEFAULT_JSON_PATH):
    """
    Save all activity dictionaries to a JSON file.
    Returns (success, message).
    """
    ensure_directories(json_path=json_path)
    try:
        payload = {
            "application": "Fitness Activity Summary",
            "total_records": len(activities),
            "activities": activities,
        }
        with open(json_path, mode="w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
        return True, f"Saved {len(activities)} records to JSON."
    except OSError as error:
        return False, f"Could not write JSON file '{json_path}': {error}"


def save_all_activities(activities, csv_path=DEFAULT_CSV_PATH, json_path=DEFAULT_JSON_PATH):
    """Save activities to both CSV and JSON files together."""
    csv_ok, csv_msg = save_to_csv(activities, csv_path=csv_path)
    json_ok, json_msg = save_to_json(activities, json_path=json_path)
    if csv_ok and json_ok:
        return True, "Data saved to CSV and JSON successfully."
    errors = []
    if not csv_ok:
        errors.append(csv_msg)
    if not json_ok:
        errors.append(json_msg)
    return False, " | ".join(errors)


def load_from_csv(csv_path=DEFAULT_CSV_PATH):
    """
    Load and validate activities from a CSV file safely.
    Returns (activities_list, warnings_list, file_ok).
    """
    warnings = []
    records = []
    seen_ids = set()

    if not os.path.exists(csv_path):
        return [], [f"CSV storage file not found at '{csv_path}'."], False

    try:
        with open(csv_path, mode="r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                return [], [f"CSV file '{csv_path}' is empty."], True

            required = {"activity_id", "date", "activity_type", "duration_minutes", "calories"}
            missing_cols = required - set(col.strip() for col in reader.fieldnames if col)
            if missing_cols:
                missing_text = ", ".join(sorted(missing_cols))
                return [], [f"CSV file '{csv_path}' is missing columns: {missing_text}."], False

            for row_num, row in enumerate(reader, start=2):
                result = validate_activity_input(row)
                if not result["is_valid"]:
                    reason = "; ".join(result["errors"])
                    warnings.append(f"Skipped malformed CSV row {row_num}: {reason}")
                    continue

                clean_item = result["cleaned_data"]
                id_key = clean_item["activity_id"].lower()
                if id_key in seen_ids:
                    warnings.append(
                        f"Skipped duplicate ID '{clean_item['activity_id']}' at CSV row {row_num}."
                    )
                    continue

                seen_ids.add(id_key)
                records.append(clean_item)

        return records, warnings, True
    except (OSError, csv.Error, UnicodeDecodeError) as error:
        return [], [f"Error reading CSV file '{csv_path}': {error}"], False


def load_from_json(json_path=DEFAULT_JSON_PATH):
    """
    Load and validate activities from a JSON file safely.
    Returns (activities_list, warnings_list, file_ok).
    """
    warnings = []
    records = []
    seen_ids = set()

    if not os.path.exists(json_path):
        return [], [f"JSON storage file not found at '{json_path}'."], False

    try:
        with open(json_path, mode="r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, ValueError) as error:
        return [], [f"Corrupted JSON file '{json_path}': {error}"], False
    except (OSError, UnicodeDecodeError) as error:
        return [], [f"Could not read JSON file '{json_path}': {error}"], False

    # Support either {"activities": [...]} or a plain list [...]
    if isinstance(data, dict):
        raw_list = data.get("activities")
    elif isinstance(data, list):
        raw_list = data
    else:
        return [], [f"Corrupted JSON structure in '{json_path}'."], False

    if not isinstance(raw_list, list):
        return [], [f"Corrupted JSON 'activities' list in '{json_path}'."], False

    for index, entry in enumerate(raw_list, start=1):
        result = validate_activity_input(entry)
        if not result["is_valid"]:
            reason = "; ".join(result["errors"])
            warnings.append(f"Skipped invalid JSON entry #{index}: {reason}")
            continue

        clean_item = result["cleaned_data"]
        id_key = clean_item["activity_id"].lower()
        if id_key in seen_ids:
            warnings.append(f"Skipped duplicate ID '{clean_item['activity_id']}' in JSON.")
            continue

        seen_ids.add(id_key)
        records.append(clean_item)

    return records, warnings, True


def load_activities(csv_path=DEFAULT_CSV_PATH, json_path=DEFAULT_JSON_PATH):
    """
    Load saved activities when the application starts.
    - Creates empty CSV and JSON files automatically if both are missing.
    - If JSON is corrupted or missing, recovers safely from CSV.
    - If CSV is missing/malformed, recovers from JSON and repairs CSV.
    Returns (activities_list, warnings_list).
    """
    ensure_directories(csv_path=csv_path, json_path=json_path)
    warnings = []

    json_exists = os.path.exists(json_path)
    csv_exists = os.path.exists(csv_path)

    if not json_exists and not csv_exists:
        save_all_activities([], csv_path=csv_path, json_path=json_path)
        warnings.append(
            "No existing storage files found. Created fresh data/activities.csv and data/activities.json."
        )
        return [], warnings

    # Try JSON first, then CSV fallback
    if json_exists:
        json_records, json_warnings, json_ok = load_from_json(json_path)
        if json_ok:
            warnings.extend(json_warnings)
            # Ensure CSV stays synced if missing
            if not csv_exists:
                save_to_csv(json_records, csv_path=csv_path)
                warnings.append("Recreated missing CSV file from JSON records.")
            if len(json_records) == 0:
                warnings.append("Activity history is currently empty. Add a new activity or import sample data.")
            return json_records, warnings
        else:
            warnings.extend(json_warnings)

    # Fallback to CSV if JSON was missing or corrupted
    if csv_exists:
        csv_records, csv_warnings, csv_ok = load_from_csv(csv_path)
        warnings.extend(csv_warnings)
        if csv_ok:
            if json_exists:
                warnings.append("Recovered activity records from CSV backup after JSON issue.")
            save_to_json(csv_records, json_path=json_path)
            if len(csv_records) == 0:
                warnings.append("Activity history is currently empty. Add a new activity or import sample data.")
            return csv_records, warnings

    # If both files were unreadable, start cleanly without crashing
    warnings.append("Both storage files could not be read cleanly. Starting with an empty list.")
    return [], warnings
