"""
cli.py
------
Interactive, menu-driven terminal interface for Fitness Activity Summary.
Shares the exact same backend modules and data files (CSV + JSON) as the Tkinter GUI.
"""

from datetime import datetime
import os
import sys

# Ensure project root is on sys.path when running cli.py directly
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modules.activity import (
    add_activity,
    delete_activity,
    generate_next_id,
    search_activity,
    view_activities,
)
from modules.analytics import calculate_summary, generate_fitness_insights
from modules.reports import export_report
from modules.storage import (
    CHARTS_DIR,
    DEFAULT_CSV_PATH,
    DEFAULT_JSON_PATH,
    REPORTS_DIR,
    load_activities,
)
from modules.validation import DISCLAIMER_TEXT, VALID_ACTIVITY_TYPES, validate_activity_input


def print_header(title):
    """Print a clean section banner in the terminal."""
    print("\n" + "=" * 62)
    print(f"  {title}")
    print("=" * 62)


def print_activity_table(records):
    """Display activity records in a formatted terminal table."""
    if not records:
        print("  No activity records found.")
        return

    print(
        f"  {'ID':<10} {'Date':<12} {'Type':<10} {'Min':>7} {'Dist(km)':>9} "
        f"{'Steps':>8} {'Cal':>7}  {'Source':<6}"
    )
    print("  " + "-" * 76)
    for item in records:
        source = "Sample" if item.get("is_sample") else "User"
        print(
            f"  {item['activity_id']:<10} {item['date']:<12} {item['activity_type']:<10} "
            f"{item['duration_minutes']:>7.1f} {item['distance_km']:>9.2f} "
            f"{item['steps']:>8,} {item['calories']:>7.1f}  {source:<6}"
        )


def cli_add_activity(activities):
    """Menu Option 1: Prompt user for activity details and save."""
    print_header("1. ADD NEW ACTIVITY")
    auto_id = generate_next_id(activities)
    print(f"Auto-generated Activity ID: {auto_id}")
    print(f"Allowed Activity Types: {', '.join(VALID_ACTIVITY_TYPES)}")

    default_date = datetime.now().strftime("%Y-%m-%d")
    date_input = input(f"Activity Date (YYYY-MM-DD) [Enter for {default_date}]: ").strip()
    if date_input == "":
        date_input = default_date

    type_input = input("Activity Type (e.g., Walking, Running, Gym): ").strip()
    duration_input = input("Duration in minutes (required, > 0): ").strip()
    distance_input = input("Distance in km (press Enter if N/A): ").strip()
    steps_input = input("Number of steps (press Enter if N/A): ").strip()
    calories_input = input("Calories burned (required, >= 0): ").strip()
    notes_input = input("Additional notes (optional): ").strip()

    raw_data = {
        "activity_id": auto_id,
        "date": date_input,
        "activity_type": type_input,
        "duration_minutes": duration_input,
        "distance_km": distance_input,
        "steps": steps_input,
        "calories": calories_input,
        "notes": notes_input,
        "is_sample": False,
    }

    check = validate_activity_input(raw_data)
    if not check["is_valid"]:
        print("\n[ERROR] Could not save activity:")
        for err in check["errors"]:
            print(f"  - {err}")
        return

    if check["warnings"]:
        print("\n[WARNING] Unusual values detected:")
        for w in check["warnings"]:
            print(f"  - {w}")
        print(f"  {DISCLAIMER_TEXT}")
        confirm = input("Do you still want to save this record? (y/n): ").strip().lower()
        if confirm not in ("y", "yes"):
            print("Save cancelled.")
            return

    success, message, _, _ = add_activity(
        activities,
        raw_data,
        csv_path=DEFAULT_CSV_PATH,
        json_path=DEFAULT_JSON_PATH,
    )
    if success:
        print(f"\n[SUCCESS] {message}")
    else:
        print(f"\n[ERROR] {message}")


def cli_view_activities(activities):
    """Menu Option 2: View all saved activities (and optionally delete one)."""
    print_header("2. VIEW ALL ACTIVITIES")
    records = view_activities(activities, newest_first=True)
    print(f"Total records: {len(records)}\n")
    print_activity_table(records)

    if records:
        choice = input("\nEnter an Activity ID to delete (or press Enter to go back): ").strip()
        if choice:
            confirm = input(f"Confirm deleting '{choice}'? (y/n): ").strip().lower()
            if confirm in ("y", "yes"):
                ok, msg = delete_activity(
                    activities,
                    choice,
                    csv_path=DEFAULT_CSV_PATH,
                    json_path=DEFAULT_JSON_PATH,
                )
                print(f"\n{'[SUCCESS]' if ok else '[ERROR]'} {msg}")


def cli_search_activities(activities):
    """Menu Option 3: Search and filter activities."""
    print_header("3. SEARCH & FILTER ACTIVITIES")
    print("Leave any filter blank to skip it.")
    id_query = input("Search by Activity ID (e.g., ACT-001 or SMP): ").strip()
    type_query = input(f"Filter by Activity Type ({'/'.join(VALID_ACTIVITY_TYPES)} or All): ").strip()
    if type_query == "":
        type_query = "All"
    exact_date = input("Exact Date (YYYY-MM-DD): ").strip()
    start_date = input("Start Date (YYYY-MM-DD): ").strip()
    end_date = input("End Date (YYYY-MM-DD): ").strip()
    sort_by = input("Sort by (date / duration / distance / calories / steps) [date]: ").strip() or "date"

    matches = search_activity(
        activities,
        activity_id=id_query,
        activity_type=type_query,
        exact_date=exact_date,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        descending=True,
    )
    print(f"\nFound {len(matches)} matching record(s):\n")
    print_activity_table(matches)


def cli_fitness_summary(activities):
    """Menu Option 4: Calculate and display full fitness analytics and insights."""
    print_header("4. FITNESS SUMMARY & ANALYTICS")
    summary = calculate_summary(activities)
    insights = generate_fitness_insights(activities, summary)

    print(f"  Total Activities         : {summary['total_activities']}")
    print(f"  Active Days              : {summary['active_days_count']}")
    print(f"  Total Distance           : {summary['total_distance_km']:.2f} km")
    print(f"  Total Walking Distance   : {summary['total_walking_distance_km']:.2f} km")
    print(f"  Total Exercise Duration  : {summary['total_duration_minutes']:.1f} minutes")
    print(f"  Total Calories Burned    : {summary['total_calories']:.1f} kcal")
    print(f"  Total Steps              : {summary['total_steps']:,}")
    print(f"  Average Session Duration : {summary['avg_duration_minutes']:.1f} minutes")
    print(f"  Average Daily Steps      : {summary['avg_daily_steps']:,.1f} steps/day")
    print(
        f"  Most Frequent Activity   : {summary['most_frequent_activity']} "
        f"({summary['most_frequent_count']} sessions)"
    )
    print(
        f"  Most Active Day          : {summary['most_active_day']} "
        f"({summary['most_active_day_duration']:.1f} min)"
    )

    print("\n  Fitness Insights:")
    for idx, line in enumerate(insights, start=1):
        print(f"    {idx}. {line}")
    print(f"\n  {DISCLAIMER_TEXT}")


def cli_generate_charts(activities):
    """Menu Option 5: Generate all 6 Matplotlib charts as PNG files in charts/."""
    print_header("5. GENERATE MATPLOTLIB CHARTS")
    try:
        from modules.charts import generate_charts
    except ImportError:
        print("[ERROR] Matplotlib is not installed. Run: pip install -r requirements.txt")
        return

    ok, saved_paths, errors = generate_charts(activities, charts_dir=CHARTS_DIR)
    if ok:
        print(f"Successfully generated {len(saved_paths)} charts in '{CHARTS_DIR}':")
        for path in saved_paths:
            print(f"  - {os.path.basename(path)}")
    else:
        print("Some charts could not be saved:")
        for err in errors:
            print(f"  - {err}")


def cli_export_reports(activities):
    """Menu Option 6: Export report in CSV, JSON, Markdown, or Plain Text."""
    print_header("6. EXPORT FITNESS REPORTS")
    print("Available formats: csv, json, markdown, txt")
    fmt = input("Enter report format [markdown]: ").strip() or "markdown"
    start_date = input("Start Date (YYYY-MM-DD, Enter for all dates): ").strip()
    end_date = input("End Date (YYYY-MM-DD, Enter for all dates): ").strip()

    ok, result, _ = export_report(
        activities,
        report_format=fmt,
        output_dir=REPORTS_DIR,
        start_date=start_date,
        end_date=end_date,
    )
    if ok:
        print(f"\n[SUCCESS] Report saved to: {result}")
    else:
        print(f"\n[ERROR] {result}")


def run_cli():
    """Run the interactive menu loop."""
    activities, warnings = load_activities(DEFAULT_CSV_PATH, DEFAULT_JSON_PATH)
    print_header("FITNESS ACTIVITY SUMMARY - TERMINAL INTERFACE")
    print(f"Loaded {len(activities)} activity records from data/activities.csv & data/activities.json.")
    if warnings:
        print("\n[Startup Notices]")
        for w in warnings:
            print(f"  - {w}")

    while True:
        print("\n--- MAIN MENU ---")
        print("1. Add Activity")
        print("2. View Activities")
        print("3. Search Activities")
        print("4. Fitness Summary")
        print("5. Generate Charts")
        print("6. Export Reports")
        print("7. Exit")

        choice = input("\nSelect an option (1-7): ").strip()
        if choice == "1":
            cli_add_activity(activities)
        elif choice == "2":
            cli_view_activities(activities)
        elif choice == "3":
            cli_search_activities(activities)
        elif choice == "4":
            cli_fitness_summary(activities)
        elif choice == "5":
            cli_generate_charts(activities)
        elif choice == "6":
            cli_export_reports(activities)
        elif choice == "7":
            print("\nGoodbye! Your activity records remain saved in data/.")
            break
        else:
            print("\n[WARNING] Invalid menu option. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    try:
        run_cli()
    except KeyboardInterrupt:
        print("\n\nProgram closed by user. Data remains safely saved.")
