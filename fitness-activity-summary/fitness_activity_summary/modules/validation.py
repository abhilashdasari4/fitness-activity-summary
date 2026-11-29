"""
validation.py
-------------
Validates activity input fields and checks configurable thresholds for unusual values.
Designed to be easy for first-year B.Tech students to read and modify.
"""

from datetime import datetime

# Allowed activity types (matches GUI dropdown and CLI menu)
VALID_ACTIVITY_TYPES = [
    "Walking",
    "Running",
    "Cycling",
    "Gym",
    "Yoga",
    "Other",
]

# Configurable thresholds for unusual fitness values (warning system)
# These are personal tracking thresholds, NOT medical limits.
MAX_REASONABLE_DURATION_MINUTES = 600.0   # 10 hours in one session
MAX_REASONABLE_DISTANCE_KM = 100.0        # 100 km in one session
MAX_REASONABLE_STEPS = 100000             # 100,000 steps in one session
MAX_REASONABLE_CALORIES = 5000.0          # 5,000 calories in one session
MIN_VALID_YEAR = 2000

DISCLAIMER_TEXT = (
    "Note: Calorie, step, and fitness summaries are personal tracking estimates, "
    "not medically accurate measurements."
)


def parse_positive_float(value, field_name, allow_zero=False, optional=False, default_value=0.0):
    """
    Convert a value to a float and check that it is valid and non-negative.
    Returns (is_valid, parsed_number, error_message).
    """
    text = str(value).strip() if value is not None else ""

    if text == "":
        if optional:
            return True, float(default_value), ""
        return False, None, f"{field_name} cannot be blank."

    try:
        number = float(text)
    except ValueError:
        return False, None, f"{field_name} must be a valid number (do not enter letters)."

    if number < 0:
        return False, None, f"{field_name} cannot be negative."

    if not allow_zero and number == 0:
        return False, None, f"{field_name} must be greater than zero."

    return True, round(number, 2), ""


def parse_non_negative_int(value, field_name, optional=False, default_value=0):
    """
    Convert a value to an integer (e.g., steps) and check that it is >= 0.
    Returns (is_valid, parsed_int, error_message).
    """
    text = str(value).strip() if value is not None else ""

    if text == "":
        if optional:
            return True, int(default_value), ""
        return False, None, f"{field_name} cannot be blank."

    try:
        # Handle inputs like "4500.0" safely while still rejecting letters
        float_val = float(text)
        if not float_val.is_integer():
            return False, None, f"{field_name} must be a whole number (no decimals)."
        number = int(float_val)
    except ValueError:
        return False, None, f"{field_name} must be a whole number (do not enter letters)."

    if number < 0:
        return False, None, f"{field_name} cannot be negative."

    return True, number, ""


def validate_date_string(date_text):
    """
    Check if a date string is valid in YYYY-MM-DD format.
    Returns (is_valid, normalized_date_str, error_message, warning_message).
    """
    text = str(date_text).strip() if date_text is not None else ""
    if text == "":
        return False, "", "Activity date cannot be blank. Use YYYY-MM-DD format.", ""

    try:
        parsed_date = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return False, "", f"Invalid date '{text}'. Please use YYYY-MM-DD format (e.g., 2026-11-23).", ""

    if parsed_date.year < MIN_VALID_YEAR:
        return False, "", f"Date year must be {MIN_VALID_YEAR} or later.", ""

    warning = ""
    today = datetime.now().date()
    if parsed_date > today:
        warning = f"The date '{text}' is in the future. Please verify if this was intentional."

    return True, parsed_date.strftime("%Y-%m-%d"), "", warning


def normalize_activity_type(activity_type):
    """
    Check if the activity type matches one of the allowed categories (case-insensitive).
    Returns (is_valid, standard_name, error_message).
    """
    text = str(activity_type).strip() if activity_type is not None else ""
    if text == "":
        return False, "", "Activity type cannot be blank."

    for valid_type in VALID_ACTIVITY_TYPES:
        if text.lower() == valid_type.lower():
            return True, valid_type, ""

    allowed_list = ", ".join(VALID_ACTIVITY_TYPES)
    return False, "", f"Invalid activity type '{text}'. Choose from: {allowed_list}."


def validate_activity_input(raw_data):
    """
    Validate a full activity dictionary before saving or importing.

    Expected keys in raw_data:
        activity_id, date, activity_type, duration_minutes,
        distance_km (optional), steps (optional), calories, notes (optional), is_sample (optional)

    Returns a dictionary:
    {
        "is_valid": bool,
        "errors": [list of error strings],
        "warnings": [list of warning strings],
        "cleaned_data": dict or None
    }
    """
    errors = []
    warnings = []

    if not isinstance(raw_data, dict):
        return {
            "is_valid": False,
            "errors": ["Activity record must be a valid dictionary."],
            "warnings": [],
            "cleaned_data": None,
        }

    # 1. Activity ID
    activity_id = str(raw_data.get("activity_id", "")).strip()
    if activity_id == "":
        errors.append("Activity ID cannot be blank.")

    # 2. Date
    date_ok, clean_date, date_err, date_warn = validate_date_string(raw_data.get("date", ""))
    if not date_ok:
        errors.append(date_err)
    elif date_warn:
        warnings.append(date_warn)

    # 3. Activity Type
    type_ok, clean_type, type_err = normalize_activity_type(raw_data.get("activity_type", ""))
    if not type_ok:
        errors.append(type_err)

    # 4. Duration (mandatory, must be > 0)
    dur_ok, clean_duration, dur_err = parse_positive_float(
        raw_data.get("duration_minutes", ""),
        "Duration (minutes)",
        allow_zero=False,
        optional=False,
    )
    if not dur_ok:
        errors.append(dur_err)

    # 5. Distance (optional, >= 0)
    dist_ok, clean_distance, dist_err = parse_positive_float(
        raw_data.get("distance_km", ""),
        "Distance (km)",
        allow_zero=True,
        optional=True,
        default_value=0.0,
    )
    if not dist_ok:
        errors.append(dist_err)

    # 6. Steps (optional, >= 0 whole number)
    steps_ok, clean_steps, steps_err = parse_non_negative_int(
        raw_data.get("steps", ""),
        "Steps",
        optional=True,
        default_value=0,
    )
    if not steps_ok:
        errors.append(steps_err)

    # 7. Calories burned (mandatory, >= 0)
    cal_ok, clean_calories, cal_err = parse_positive_float(
        raw_data.get("calories", ""),
        "Calories burned",
        allow_zero=True,
        optional=False,
    )
    if not cal_ok:
        errors.append(cal_err)

    # 8. Notes and sample flag
    clean_notes = str(raw_data.get("notes", "")).strip()
    raw_sample = raw_data.get("is_sample", False)
    if isinstance(raw_sample, str):
        is_sample = raw_sample.strip().lower() in ("true", "1", "yes")
    else:
        is_sample = bool(raw_sample)

    if errors:
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
            "cleaned_data": None,
        }

    # Check unusual high values (configurable thresholds)
    if clean_duration > MAX_REASONABLE_DURATION_MINUTES:
        warnings.append(
            f"Unusually high duration ({clean_duration} min > {MAX_REASONABLE_DURATION_MINUTES} min)."
        )
    if clean_distance > MAX_REASONABLE_DISTANCE_KM:
        warnings.append(
            f"Unusually high distance ({clean_distance} km > {MAX_REASONABLE_DISTANCE_KM} km)."
        )
    if clean_steps > MAX_REASONABLE_STEPS:
        warnings.append(
            f"Unusually high step count ({clean_steps:,} steps > {MAX_REASONABLE_STEPS:,})."
        )
    if clean_calories > MAX_REASONABLE_CALORIES:
        warnings.append(
            f"Unusually high calories burned ({clean_calories} kcal > {MAX_REASONABLE_CALORIES} kcal)."
        )

    cleaned_data = {
        "activity_id": activity_id,
        "date": clean_date,
        "activity_type": clean_type,
        "duration_minutes": clean_duration,
        "distance_km": clean_distance,
        "steps": clean_steps,
        "calories": clean_calories,
        "notes": clean_notes,
        "is_sample": is_sample,
    }

    return {
        "is_valid": True,
        "errors": [],
        "warnings": warnings,
        "cleaned_data": cleaned_data,
    }
