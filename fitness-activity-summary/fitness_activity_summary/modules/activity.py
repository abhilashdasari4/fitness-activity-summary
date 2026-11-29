"""
activity.py
-----------
Core activity management functions:
- generate_next_id()
- add_activity()
- view_activities()
- delete_activity()
- search_activity()
- import_activities_from_csv()
"""

import csv
import os

from modules.storage import (
    DEFAULT_CSV_PATH,
    DEFAULT_JSON_PATH,
    save_all_activities,
)
from modules.validation import validate_activity_input


def generate_next_id(activities, prefix="ACT"):
    """
    Generate the next unique Activity ID like ACT-001, ACT-002, etc.
    Sample records use SMP-NNN so user entries stay cleanly numbered.
    """
    highest_number = 0
    existing_ids = set()

    for item in activities:
        act_id = str(item.get("activity_id", "")).strip()
        existing_ids.add(act_id.upper())
        if act_id.upper().startswith(prefix.upper() + "-"):
            number_part = act_id.split("-")[-1]
            if number_part.isdigit():
                num = int(number_part)
                if num > highest_number:
                    highest_number = num

    next_number = highest_number + 1
    candidate = f"{prefix}-{next_number:03d}"
    while candidate.upper() in existing_ids:
        next_number += 1
        candidate = f"{prefix}-{next_number:03d}"
    return candidate


def is_duplicate_id(activities, activity_id):
    """Check if an Activity ID already exists (case-insensitive)."""
    target = str(activity_id).strip().lower()
    for item in activities:
        if str(item.get("activity_id", "")).strip().lower() == target:
            return True
    return False


def add_activity(
    activities,
    raw_data,
    csv_path=DEFAULT_CSV_PATH,
    json_path=DEFAULT_JSON_PATH,
):
    """
    Validate and add a new activity record, then save to CSV and JSON.
    Returns (success, message, warnings, added_record).
    """
    validation = validate_activity_input(raw_data)
    if not validation["is_valid"]:
        error_text = "\n".join(validation["errors"])
        return False, error_text, validation["warnings"], None

    clean_record = validation["cleaned_data"]

    if is_duplicate_id(activities, clean_record["activity_id"]):
        return (
            False,
            f"Duplicate Activity ID '{clean_record['activity_id']}'. Every activity must have a unique ID.",
            validation["warnings"],
            None,
        )

    activities.append(clean_record)
    saved, save_msg = save_all_activities(activities, csv_path=csv_path, json_path=json_path)
    if not saved:
        # Roll back in-memory list if disk write failed
        activities.pop()
        return False, f"Failed to save activity: {save_msg}", validation["warnings"], None

    return (
        True,
        f"Activity '{clean_record['activity_id']}' saved successfully!",
        validation["warnings"],
        clean_record,
    )


def view_activities(activities, newest_first=True):
    """
    Return a copy of all activities sorted by date (and ID as tie-breaker).
    """
    return sorted(
        activities,
        key=lambda item: (item.get("date", ""), item.get("activity_id", "")),
        reverse=newest_first,
    )


def delete_activity(
    activities,
    activity_id,
    csv_path=DEFAULT_CSV_PATH,
    json_path=DEFAULT_JSON_PATH,
):
    """
    Delete an activity by its ID and update CSV and JSON files.
    Returns (success, message).
    """
    target = str(activity_id).strip().lower()
    index_to_remove = -1

    for idx, item in enumerate(activities):
        if str(item.get("activity_id", "")).strip().lower() == target:
            index_to_remove = idx
            break

    if index_to_remove == -1:
        return False, f"Activity ID '{activity_id}' was not found."

    removed_record = activities.pop(index_to_remove)
    saved, save_msg = save_all_activities(activities, csv_path=csv_path, json_path=json_path)
    if not saved:
        # Restore record if save fails
        activities.insert(index_to_remove, removed_record)
        return False, f"Could not update storage files: {save_msg}"

    return True, f"Deleted activity '{removed_record['activity_id']}' successfully."


def search_activity(
    activities,
    activity_id="",
    activity_type="All",
    exact_date="",
    start_date="",
    end_date="",
    sort_by="date",
    descending=True,
):
    """
    Search and filter activities by ID, type, exact date, or date range,
    and sort results by date, duration, distance, calories, or steps.
    """
    id_query = str(activity_id).strip().lower()
    type_query = str(activity_type).strip().lower()
    exact_query = str(exact_date).strip()
    start_query = str(start_date).strip()
    end_query = str(end_date).strip()

    matches = []
    for item in activities:
        if id_query and id_query not in str(item.get("activity_id", "")).lower():
            continue

        if type_query and type_query != "all":
            if str(item.get("activity_type", "")).lower() != type_query:
                continue

        item_date = str(item.get("date", ""))
        if exact_query and item_date != exact_query:
            continue

        if start_query and item_date < start_query:
            continue

        if end_query and item_date > end_query:
            continue

        matches.append(item)

    sort_key_map = {
        "date": lambda x: (x.get("date", ""), x.get("activity_id", "")),
        "duration": lambda x: float(x.get("duration_minutes", 0.0)),
        "distance": lambda x: float(x.get("distance_km", 0.0)),
        "calories": lambda x: float(x.get("calories", 0.0)),
        "steps": lambda x: int(x.get("steps", 0)),
    }
    key_func = sort_key_map.get(str(sort_by).strip().lower(), sort_key_map["date"])
    return sorted(matches, key=key_func, reverse=descending)


def import_activities_from_csv(
    import_file_path,
    activities,
    csv_path=DEFAULT_CSV_PATH,
    json_path=DEFAULT_JSON_PATH,
):
    """
    Import activities from an external CSV file.
    - Checks required columns
    - Validates every row
    - Skips invalid rows safely and records row numbers & reasons
    - Prevents duplicate Activity IDs
    - Updates CSV & JSON storage

    Returns a dictionary:
    {
        "success": bool,
        "error": str,
        "imported_count": int,
        "rejected_rows": [{"row_number": int, "activity_id": str, "reason": str}, ...],
        "warnings": [str, ...],
    }
    """
    if not import_file_path or not os.path.exists(import_file_path):
        return {
            "success": False,
            "error": "Selected CSV file does not exist.",
            "imported_count": 0,
            "rejected_rows": [],
            "warnings": [],
        }

    required_columns = {
        "activity_id",
        "date",
        "activity_type",
        "duration_minutes",
        "distance_km",
        "steps",
        "calories",
    }

    imported_records = []
    rejected_rows = []
    warnings = []

    # Track all existing IDs to avoid duplicates
    seen_ids = {str(item.get("activity_id", "")).strip().lower() for item in activities}

    try:
        with open(import_file_path, mode="r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                return {
                    "success": False,
                    "error": "The selected CSV file is empty or missing a header row.",
                    "imported_count": 0,
                    "rejected_rows": [],
                    "warnings": [],
                }

            clean_headers = {col.strip() for col in reader.fieldnames if col}
            missing = required_columns - clean_headers
            if missing:
                missing_str = ", ".join(sorted(missing))
                return {
                    "success": False,
                    "error": f"Missing required CSV columns: {missing_str}",
                    "imported_count": 0,
                    "rejected_rows": [],
                    "warnings": [],
                }

            for row_num, row in enumerate(reader, start=2):
                # Clean keys/values in case of extra whitespace
                cleaned_row = {
                    str(k).strip(): (v.strip() if isinstance(v, str) else v)
                    for k, v in row.items()
                    if k is not None
                }

                # Skip completely blank lines
                if all(str(val).strip() == "" for val in cleaned_row.values()):
                    continue

                raw_id = str(cleaned_row.get("activity_id", "")).strip()
                validation = validate_activity_input(cleaned_row)

                if not validation["is_valid"]:
                    rejected_rows.append(
                        {
                            "row_number": row_num,
                            "activity_id": raw_id or "(blank)",
                            "reason": "; ".join(validation["errors"]),
                        }
                    )
                    continue

                clean_item = validation["cleaned_data"]
                id_key = clean_item["activity_id"].lower()
                if id_key in seen_ids:
                    rejected_rows.append(
                        {
                            "row_number": row_num,
                            "activity_id": clean_item["activity_id"],
                            "reason": f"Duplicate Activity ID '{clean_item['activity_id']}' already exists.",
                        }
                    )
                    continue

                seen_ids.add(id_key)
                imported_records.append(clean_item)
                for w in validation["warnings"]:
                    warnings.append(f"Row {row_num} ({clean_item['activity_id']}): {w}")

    except (OSError, csv.Error, UnicodeDecodeError) as error:
        return {
            "success": False,
            "error": f"Failed to read CSV file: {error}",
            "imported_count": 0,
            "rejected_rows": [],
            "warnings": [],
        }

    if imported_records:
        activities.extend(imported_records)
        saved, save_msg = save_all_activities(activities, csv_path=csv_path, json_path=json_path)
        if not saved:
            # Roll back if save failed
            for _ in imported_records:
                activities.pop()
            return {
                "success": False,
                "error": f"Records were validated but could not be saved: {save_msg}",
                "imported_count": 0,
                "rejected_rows": rejected_rows,
                "warnings": warnings,
            }

    return {
        "success": True,
        "error": "",
        "imported_count": len(imported_records),
        "rejected_rows": rejected_rows,
        "warnings": warnings,
    }
