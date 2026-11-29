"""
analytics.py
------------
Calculates fitness totals, averages, weekly/monthly performance,
most frequent activity, most active day, and beginner-friendly insights.
"""

from datetime import datetime


def calculate_summary(activities):
    """
    Calculate all summary statistics from the given list of activity dictionaries.
    Returns a dictionary with totals, averages, and grouped summaries.
    """
    total_activities = len(activities)
    if total_activities == 0:
        return {
            "total_activities": 0,
            "total_distance_km": 0.0,
            "total_walking_distance_km": 0.0,
            "total_duration_minutes": 0.0,
            "total_calories": 0.0,
            "total_steps": 0,
            "avg_duration_minutes": 0.0,
            "avg_daily_steps": 0.0,
            "active_days_count": 0,
            "most_frequent_activity": "N/A",
            "most_frequent_count": 0,
            "most_active_day": "N/A",
            "most_active_day_duration": 0.0,
            "most_active_day_steps": 0,
            "activity_type_counts": {},
            "daily_totals": {},
            "weekly_performance": [],
            "monthly_performance": [],
        }

    total_distance = 0.0
    total_walking_distance = 0.0
    total_duration = 0.0
    total_calories = 0.0
    total_steps = 0

    type_counts = {}
    daily_totals = {}
    weekly_totals = {}
    monthly_totals = {}

    for item in activities:
        act_type = item.get("activity_type", "Other")
        duration = float(item.get("duration_minutes", 0.0))
        distance = float(item.get("distance_km", 0.0))
        steps = int(item.get("steps", 0))
        calories = float(item.get("calories", 0.0))
        date_str = str(item.get("date", ""))

        total_distance += distance
        if act_type.lower() == "walking":
            total_walking_distance += distance
        total_duration += duration
        total_calories += calories
        total_steps += steps

        # Count activity types
        type_counts[act_type] = type_counts.get(act_type, 0) + 1

        # Group by date
        if date_str not in daily_totals:
            daily_totals[date_str] = {
                "date": date_str,
                "activities": 0,
                "duration_minutes": 0.0,
                "distance_km": 0.0,
                "walking_distance_km": 0.0,
                "steps": 0,
                "calories": 0.0,
            }
        daily_totals[date_str]["activities"] += 1
        daily_totals[date_str]["duration_minutes"] += duration
        daily_totals[date_str]["distance_km"] += distance
        if act_type.lower() == "walking":
            daily_totals[date_str]["walking_distance_km"] += distance
        daily_totals[date_str]["steps"] += steps
        daily_totals[date_str]["calories"] += calories

        # Group by ISO Week (YYYY-Www) and Month (YYYY-MM)
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d").date()
            iso_year, iso_week, _ = dt.isocalendar()
            week_key = f"{iso_year}-W{iso_week:02d}"
            month_key = dt.strftime("%Y-%m")
        except ValueError:
            week_key = "Unknown"
            month_key = "Unknown"

        if week_key not in weekly_totals:
            weekly_totals[week_key] = {
                "week": week_key,
                "activities": 0,
                "duration_minutes": 0.0,
                "distance_km": 0.0,
                "steps": 0,
                "calories": 0.0,
            }
        weekly_totals[week_key]["activities"] += 1
        weekly_totals[week_key]["duration_minutes"] += duration
        weekly_totals[week_key]["distance_km"] += distance
        weekly_totals[week_key]["steps"] += steps
        weekly_totals[week_key]["calories"] += calories

        if month_key not in monthly_totals:
            monthly_totals[month_key] = {
                "month": month_key,
                "activities": 0,
                "duration_minutes": 0.0,
                "distance_km": 0.0,
                "walking_distance_km": 0.0,
                "steps": 0,
                "calories": 0.0,
            }
        monthly_totals[month_key]["activities"] += 1
        monthly_totals[month_key]["duration_minutes"] += duration
        monthly_totals[month_key]["distance_km"] += distance
        if act_type.lower() == "walking":
            monthly_totals[month_key]["walking_distance_km"] += distance
        monthly_totals[month_key]["steps"] += steps
        monthly_totals[month_key]["calories"] += calories

    active_days_count = len(daily_totals)
    avg_duration = total_duration / total_activities
    avg_daily_steps = total_steps / active_days_count if active_days_count > 0 else 0.0

    # Most frequent activity
    most_frequent_activity = max(type_counts, key=lambda k: type_counts[k])
    most_frequent_count = type_counts[most_frequent_activity]

    # Most active day (highest total exercise duration, steps as tie-breaker)
    most_active_day = max(
        daily_totals,
        key=lambda d: (daily_totals[d]["duration_minutes"], daily_totals[d]["steps"]),
    )
    most_active_day_duration = daily_totals[most_active_day]["duration_minutes"]
    most_active_day_steps = daily_totals[most_active_day]["steps"]

    # Sort weekly & monthly performance chronologically
    weekly_performance = []
    for week_key in sorted(weekly_totals.keys()):
        entry = weekly_totals[week_key]
        entry["duration_minutes"] = round(entry["duration_minutes"], 2)
        entry["distance_km"] = round(entry["distance_km"], 2)
        entry["calories"] = round(entry["calories"], 2)
        weekly_performance.append(entry)

    monthly_performance = []
    for month_key in sorted(monthly_totals.keys()):
        entry = monthly_totals[month_key]
        entry["duration_minutes"] = round(entry["duration_minutes"], 2)
        entry["distance_km"] = round(entry["distance_km"], 2)
        entry["walking_distance_km"] = round(entry["walking_distance_km"], 2)
        entry["calories"] = round(entry["calories"], 2)
        monthly_performance.append(entry)

    return {
        "total_activities": total_activities,
        "total_distance_km": round(total_distance, 2),
        "total_walking_distance_km": round(total_walking_distance, 2),
        "total_duration_minutes": round(total_duration, 2),
        "total_calories": round(total_calories, 2),
        "total_steps": int(total_steps),
        "avg_duration_minutes": round(avg_duration, 2),
        "avg_daily_steps": round(avg_daily_steps, 1),
        "active_days_count": active_days_count,
        "most_frequent_activity": most_frequent_activity,
        "most_frequent_count": most_frequent_count,
        "most_active_day": most_active_day,
        "most_active_day_duration": round(most_active_day_duration, 2),
        "most_active_day_steps": int(most_active_day_steps),
        "activity_type_counts": type_counts,
        "daily_totals": daily_totals,
        "weekly_performance": weekly_performance,
        "monthly_performance": monthly_performance,
    }


def generate_fitness_insights(activities, summary=None):
    """
    Generate simple, rule-based fitness insights from recorded activities.
    Does not use complex AI or machine learning.
    """
    if summary is None:
        summary = calculate_summary(activities)

    if summary["total_activities"] == 0:
        return [
            "No activities recorded yet. Add your first walk or workout to unlock insights.",
        ]

    insights = []

    # 1. Most frequent habit
    insights.append(
        f"Top Activity: {summary['most_frequent_activity']} is your most frequent activity "
        f"({summary['most_frequent_count']} of {summary['total_activities']} sessions)."
    )

    # 2. Average daily steps observation
    avg_steps = summary["avg_daily_steps"]
    if avg_steps >= 10000:
        insights.append(
            f"Strong Daily Movement: You average {avg_steps:,.0f} steps per active day, "
            "above a common 10,000-step daily benchmark."
        )
    elif avg_steps >= 7000:
        insights.append(
            f"Steady Daily Movement: You average {avg_steps:,.0f} steps per active day, "
            "close to a 10,000-step goal."
        )
    elif avg_steps > 0:
        insights.append(
            f"Room to Grow Steps: Your active-day average is {avg_steps:,.0f} steps. "
            "Adding a short 15-minute walk can steadily raise your daily average."
        )

    # 3. Average session duration
    avg_dur = summary["avg_duration_minutes"]
    if avg_dur >= 45:
        insights.append(
            f"Consistent Session Length: Your average workout lasts {avg_dur:.1f} minutes."
        )
    else:
        insights.append(
            f"Quick Sessions: Your average workout is {avg_dur:.1f} minutes across "
            f"{summary['active_days_count']} active days."
        )

    # 4. Activity variety
    variety_count = len(summary["activity_type_counts"])
    if variety_count >= 4:
        insights.append(
            f"Great Variety: You have logged {variety_count} different activity types, "
            "which helps balance cardio and strength routines."
        )
    elif variety_count == 1:
        insights.append(
            "Single Activity Focus: Try mixing in stretching, yoga, or cycling for variety."
        )
    else:
        insights.append(
            f"Balanced Mix: You have recorded {variety_count} different types of physical activities."
        )

    # 5. Most active day and recent weekly comparison
    insights.append(
        f"Peak Day: {summary['most_active_day']} was your most active day with "
        f"{summary['most_active_day_duration']:.0f} minutes and {summary['most_active_day_steps']:,} steps."
    )

    weekly = summary["weekly_performance"]
    if len(weekly) >= 2:
        prev_week = weekly[-2]
        last_week = weekly[-1]
        diff = last_week["duration_minutes"] - prev_week["duration_minutes"]
        if diff > 0:
            insights.append(
                f"Weekly Trend: {last_week['week']} had {diff:.0f} more exercise minutes than {prev_week['week']}."
            )
        elif diff < 0:
            insights.append(
                f"Weekly Trend: {last_week['week']} had {abs(diff):.0f} fewer exercise minutes than {prev_week['week']}."
            )
        else:
            insights.append(
                f"Weekly Trend: {last_week['week']} matched {prev_week['week']} in total exercise minutes."
            )

    return insights
