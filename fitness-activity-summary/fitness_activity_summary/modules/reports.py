"""
reports.py
----------
Generates and exports fitness reports in CSV, JSON, Markdown, and Plain-Text formats.
Reports are saved inside the reports/ folder.
"""

import csv
import json
import os
from datetime import datetime

from modules.activity import search_activity
from modules.analytics import calculate_summary, generate_fitness_insights
from modules.storage import CSV_FIELDNAMES, REPORTS_DIR, ensure_directories
from modules.validation import DISCLAIMER_TEXT, validate_date_string


def build_report_data(activities, start_date="", end_date=""):
    """
    Filter activities by date range (if provided) and compute report summary data.
    Returns (is_valid, report_dict, error_message).
    """
    start_str = str(start_date).strip()
    end_str = str(end_date).strip()

    if start_str:
        ok, clean_start, err, _ = validate_date_string(start_str)
        if not ok:
            return False, None, f"Start Date Error: {err}"
        start_str = clean_start

    if end_str:
        ok, clean_end, err, _ = validate_date_string(end_str)
        if not ok:
            return False, None, f"End Date Error: {err}"
        end_str = clean_end

    if start_str and end_str and start_str > end_str:
        return False, None, "Start date cannot be after end date."

    filtered = search_activity(
        activities,
        start_date=start_str,
        end_date=end_str,
        sort_by="date",
        descending=True,
    )

    summary = calculate_summary(filtered)
    insights = generate_fitness_insights(filtered, summary)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if start_str and end_str:
        date_range_label = f"{start_str} to {end_str}"
    elif start_str:
        date_range_label = f"From {start_str} onwards"
    elif end_str:
        date_range_label = f"Up to {end_str}"
    else:
        date_range_label = "All Recorded Dates"

    report_dict = {
        "report_title": "Fitness Activity Summary Report",
        "generated_at": generated_at,
        "date_range": date_range_label,
        "summary": summary,
        "insights": insights,
        "disclaimer": DISCLAIMER_TEXT,
        "activities": filtered,
    }
    return True, report_dict, ""


def format_report_text(report_data):
    """Format report data as readable plain text."""
    s = report_data["summary"]
    lines = [
        "============================================================",
        "               FITNESS ACTIVITY SUMMARY REPORT              ",
        "============================================================",
        f"Generated On      : {report_data['generated_at']}",
        f"Date Range        : {report_data['date_range']}",
        "------------------------------------------------------------",
        "SUMMARY STATISTICS",
        f"  Total Activities        : {s['total_activities']}",
        f"  Total Distance          : {s['total_distance_km']:.2f} km",
        f"  Total Walking Distance  : {s['total_walking_distance_km']:.2f} km",
        f"  Total Duration          : {s['total_duration_minutes']:.1f} minutes",
        f"  Total Calories Burned   : {s['total_calories']:.1f} kcal",
        f"  Total Steps             : {s['total_steps']:,}",
        "------------------------------------------------------------",
        "AVERAGE PERFORMANCE & HIGHLIGHTS",
        f"  Avg Exercise Duration   : {s['avg_duration_minutes']:.1f} min/session",
        f"  Avg Daily Steps         : {s['avg_daily_steps']:,.1f} steps/active day",
        f"  Most Frequent Activity  : {s['most_frequent_activity']} ({s['most_frequent_count']} sessions)",
        f"  Most Active Day         : {s['most_active_day']} ({s['most_active_day_duration']:.1f} min)",
        "------------------------------------------------------------",
        "FITNESS INSIGHTS",
    ]
    for idx, insight in enumerate(report_data["insights"], start=1):
        lines.append(f"  {idx}. {insight}")

    lines.append("------------------------------------------------------------")
    lines.append("ACTIVITY RECORDS")
    if not report_data["activities"]:
        lines.append("  No activity records found in this date range.")
    else:
        lines.append(
            f"  {'ID':<10} {'Date':<12} {'Type':<10} {'Dur(m)':>7} {'Dist(km)':>9} {'Steps':>8} {'Cal':>7}"
        )
        for item in report_data["activities"]:
            lines.append(
                f"  {item['activity_id']:<10} {item['date']:<12} {item['activity_type']:<10} "
                f"{item['duration_minutes']:>7.1f} {item['distance_km']:>9.2f} "
                f"{item['steps']:>8,} {item['calories']:>7.1f}"
            )

    lines.append("------------------------------------------------------------")
    lines.append(report_data["disclaimer"])
    lines.append("============================================================")
    return "\n".join(lines)


def format_report_markdown(report_data):
    """Format report data as Markdown."""
    s = report_data["summary"]
    lines = [
        "# Fitness Activity Summary Report",
        "",
        f"- **Generated On:** {report_data['generated_at']}",
        f"- **Selected Date Range:** {report_data['date_range']}",
        "",
        "## Summary Statistics",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total Activities | {s['total_activities']} |",
        f"| Total Distance | {s['total_distance_km']:.2f} km |",
        f"| Total Walking Distance | {s['total_walking_distance_km']:.2f} km |",
        f"| Total Duration | {s['total_duration_minutes']:.1f} minutes |",
        f"| Total Calories Burned | {s['total_calories']:.1f} kcal |",
        f"| Total Steps | {s['total_steps']:,} |",
        f"| Average Exercise Duration | {s['avg_duration_minutes']:.1f} min/session |",
        f"| Average Daily Steps | {s['avg_daily_steps']:,.1f} steps/active day |",
        f"| Most Frequent Activity | {s['most_frequent_activity']} ({s['most_frequent_count']} sessions) |",
        f"| Most Active Day | {s['most_active_day']} ({s['most_active_day_duration']:.1f} min) |",
        "",
        "## Fitness Insights",
        "",
    ]
    for insight in report_data["insights"]:
        lines.append(f"- {insight}")

    lines.extend(["", "## Activity Records", ""])
    if not report_data["activities"]:
        lines.append("_No activity records found in this date range._")
    else:
        lines.append("| ID | Date | Type | Duration (min) | Distance (km) | Steps | Calories | Source |")
        lines.append("|---|---|---|---:|---:|---:|---:|---|")
        for item in report_data["activities"]:
            source_label = "Sample" if item.get("is_sample") else "User"
            lines.append(
                f"| {item['activity_id']} | {item['date']} | {item['activity_type']} | "
                f"{item['duration_minutes']:.1f} | {item['distance_km']:.2f} | "
                f"{item['steps']:,} | {item['calories']:.1f} | {source_label} |"
            )

    lines.extend(["", f"> {report_data['disclaimer']}", ""])
    return "\n".join(lines)


def export_report(
    activities,
    report_format="txt",
    output_dir=REPORTS_DIR,
    start_date="",
    end_date="",
):
    """
    Export a fitness report in 'csv', 'json', 'markdown' ('md'), or 'txt' format.
    Saves the file in output_dir and returns (success, file_path_or_error, preview_text).
    """
    ensure_directories()
    os.makedirs(output_dir, exist_ok=True)

    valid, report_data, err = build_report_data(activities, start_date=start_date, end_date=end_date)
    if not valid:
        return False, err, ""

    fmt = str(report_format).strip().lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if fmt in ("txt", "text", "plain-text", "plain text"):
        ext = "txt"
        content = format_report_text(report_data)
    elif fmt in ("md", "markdown"):
        ext = "md"
        content = format_report_markdown(report_data)
    elif fmt == "json":
        ext = "json"
        content = json.dumps(report_data, indent=2)
    elif fmt == "csv":
        ext = "csv"
        file_path = os.path.join(output_dir, f"fitness_report_{timestamp}.csv")
        try:
            s = report_data["summary"]
            with open(file_path, mode="w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Fitness Activity Summary Report"])
                writer.writerow(["Generated On", report_data["generated_at"]])
                writer.writerow(["Date Range", report_data["date_range"]])
                writer.writerow(["Total Activities", s["total_activities"]])
                writer.writerow(["Total Distance (km)", s["total_distance_km"]])
                writer.writerow(["Total Walking Distance (km)", s["total_walking_distance_km"]])
                writer.writerow(["Total Duration (min)", s["total_duration_minutes"]])
                writer.writerow(["Total Calories (kcal)", s["total_calories"]])
                writer.writerow(["Total Steps", s["total_steps"]])
                writer.writerow(["Average Duration (min)", s["avg_duration_minutes"]])
                writer.writerow(["Average Daily Steps", s["avg_daily_steps"]])
                writer.writerow(["Most Frequent Activity", s["most_frequent_activity"]])
                writer.writerow(["Most Active Day", s["most_active_day"]])
                writer.writerow(["Disclaimer", report_data["disclaimer"]])
                writer.writerow([])
                writer.writerow(CSV_FIELDNAMES)
                for item in report_data["activities"]:
                    writer.writerow([item.get(col, "") for col in CSV_FIELDNAMES])

            with open(file_path, mode="r", encoding="utf-8") as read_back:
                preview_text = read_back.read()
            return True, file_path, preview_text
        except OSError as error:
            return False, f"Failed to export CSV report: {error}", ""
    else:
        return False, f"Unsupported report format '{report_format}'. Choose csv, json, markdown, or txt.", ""

    file_path = os.path.join(output_dir, f"fitness_report_{timestamp}.{ext}")
    try:
        with open(file_path, mode="w", encoding="utf-8") as file:
            file.write(content)
        return True, file_path, content
    except OSError as error:
        return False, f"Failed to export {ext.upper()} report: {error}", ""
