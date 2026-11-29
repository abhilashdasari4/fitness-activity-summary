"""
charts.py
---------
Creates Matplotlib charts using real saved activity data.
Uses matplotlib.figure.Figure so charts can be cleanly embedded in Tkinter
AND saved directly as PNG images in the charts/ folder.
"""

import os
from matplotlib.figure import Figure

from modules.analytics import calculate_summary
from modules.storage import CHARTS_DIR, ensure_directories

# Consistent blue/green dashboard color palette
PRIMARY_BLUE = "#1D6FE8"
ACCENT_GREEN = "#16A34A"
TEAL_COLOR = "#0D9488"
AMBER_COLOR = "#EA580C"
SLATE_TEXT = "#1E293B"
GRID_COLOR = "#E2E8F0"

PIE_COLORS = [
    "#1D6FE8",
    "#16A34A",
    "#0D9488",
    "#F59E0B",
    "#6366F1",
    "#64748B",
]


def _make_empty_figure(title, message="No activity data available yet."):
    """Create a clean placeholder figure when there is no data to plot."""
    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    ax.set_facecolor("#F8FAFC")
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=12,
        color="#64748B",
        transform=ax.transAxes,
    )
    ax.set_title(title, fontsize=13, fontweight="bold", color=SLATE_TEXT, pad=12)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#CBD5E1")
    fig.tight_layout()
    return fig


def _style_axis(ax, title, xlabel, ylabel):
    """Apply consistent readable styling to a chart axis."""
    ax.set_facecolor("#FAFCFF")
    ax.set_title(title, fontsize=12, fontweight="bold", color=SLATE_TEXT, pad=10)
    ax.set_xlabel(xlabel, fontsize=10, color=SLATE_TEXT)
    ax.set_ylabel(ylabel, fontsize=10, color=SLATE_TEXT)
    ax.grid(axis="y", linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")


def create_daily_steps_chart(activities, max_days=14):
    """1. Daily steps bar chart."""
    summary = calculate_summary(activities)
    daily = summary["daily_totals"]
    if not daily:
        return _make_empty_figure("Daily Steps")

    sorted_dates = sorted(daily.keys())[-max_days:]
    labels = [d[5:] for d in sorted_dates]  # MM-DD for readability
    values = [daily[d]["steps"] for d in sorted_dates]

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    bars = ax.bar(labels, values, color=PRIMARY_BLUE, width=0.6)
    _style_axis(ax, "Daily Steps (Recent Active Days)", "Date (MM-DD)", "Steps")
    ax.tick_params(axis="x", rotation=35, labelsize=8.5)

    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax.annotate(
                f"{int(height):,}",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.5,
                color=SLATE_TEXT,
            )

    fig.tight_layout()
    return fig


def create_weekly_duration_chart(activities):
    """2. Weekly exercise duration chart."""
    summary = calculate_summary(activities)
    weekly = summary["weekly_performance"]
    if not weekly:
        return _make_empty_figure("Weekly Exercise Duration")

    labels = [w["week"] for w in weekly]
    values = [w["duration_minutes"] for w in weekly]

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    bars = ax.bar(labels, values, color=ACCENT_GREEN, width=0.55)
    _style_axis(ax, "Weekly Exercise Duration", "ISO Week", "Total Duration (Minutes)")
    ax.tick_params(axis="x", rotation=25, labelsize=8.5)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{height:.0f}m",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            color=SLATE_TEXT,
        )

    fig.tight_layout()
    return fig


def create_monthly_walking_distance_chart(activities):
    """3. Monthly walking distance chart."""
    summary = calculate_summary(activities)
    monthly = summary["monthly_performance"]
    if not monthly:
        return _make_empty_figure("Monthly Walking Distance")

    labels = [m["month"] for m in monthly]
    walking_values = [m["walking_distance_km"] for m in monthly]

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    bars = ax.bar(labels, walking_values, color=TEAL_COLOR, width=0.5)
    _style_axis(ax, "Monthly Walking Distance", "Month (YYYY-MM)", "Walking Distance (km)")
    ax.tick_params(axis="x", labelsize=9)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{height:.1f} km",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=SLATE_TEXT,
        )

    fig.tight_layout()
    return fig


def create_calories_burned_chart(activities, max_days=14):
    """4. Calories burned line chart."""
    summary = calculate_summary(activities)
    daily = summary["daily_totals"]
    if not daily:
        return _make_empty_figure("Calories Burned Over Time")

    sorted_dates = sorted(daily.keys())[-max_days:]
    labels = [d[5:] for d in sorted_dates]
    values = [daily[d]["calories"] for d in sorted_dates]

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    ax.plot(labels, values, marker="o", linewidth=2.4, markersize=6, color=AMBER_COLOR)
    ax.fill_between(range(len(labels)), values, alpha=0.14, color=AMBER_COLOR)
    _style_axis(ax, "Daily Calories Burned (Estimates)", "Date (MM-DD)", "Calories (kcal)")
    ax.tick_params(axis="x", rotation=35, labelsize=8.5)
    fig.tight_layout()
    return fig


def create_activity_distribution_pie_chart(activities):
    """5. Activity type distribution pie chart."""
    summary = calculate_summary(activities)
    counts = summary["activity_type_counts"]
    if not counts:
        return _make_empty_figure("Activity Type Distribution")

    labels = list(counts.keys())
    sizes = list(counts.values())

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax = fig.add_subplot(111)
    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        startangle=140,
        colors=PIE_COLORS[: len(labels)],
        pctdistance=0.75,
        textprops={"fontsize": 9.5, "color": SLATE_TEXT},
    )
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")

    ax.set_title("Activity Type Distribution", fontsize=12, fontweight="bold", color=SLATE_TEXT, pad=10)
    ax.axis("equal")
    fig.tight_layout()
    return fig


def create_daily_comparison_chart(activities, max_days=10):
    """6. Daily activity comparison chart (Duration vs Calories)."""
    summary = calculate_summary(activities)
    daily = summary["daily_totals"]
    if not daily:
        return _make_empty_figure("Daily Activity Comparison")

    sorted_dates = sorted(daily.keys())[-max_days:]
    labels = [d[5:] for d in sorted_dates]
    durations = [daily[d]["duration_minutes"] for d in sorted_dates]
    calories = [daily[d]["calories"] for d in sorted_dates]

    fig = Figure(figsize=(7.5, 4.4), dpi=100, facecolor="white")
    ax1 = fig.add_subplot(111)

    x_positions = list(range(len(labels)))
    bar_width = 0.38

    bars1 = ax1.bar(
        [x - bar_width / 2 for x in x_positions],
        durations,
        width=bar_width,
        color=PRIMARY_BLUE,
        label="Duration (min)",
    )
    ax1.set_ylabel("Duration (Minutes)", color=PRIMARY_BLUE, fontsize=10)
    ax1.set_xlabel("Date (MM-DD)", color=SLATE_TEXT, fontsize=10)
    ax1.set_xticks(x_positions)
    ax1.set_xticklabels(labels, rotation=30, fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.5, color=GRID_COLOR)
    ax1.spines["top"].set_visible(False)

    ax2 = ax1.twinx()
    bars2 = ax2.bar(
        [x + bar_width / 2 for x in x_positions],
        calories,
        width=bar_width,
        color=ACCENT_GREEN,
        label="Calories (kcal)",
    )
    ax2.set_ylabel("Calories (kcal)", color=ACCENT_GREEN, fontsize=10)
    ax2.spines["top"].set_visible(False)

    ax1.set_title(
        "Daily Activity Comparison: Duration vs Calories",
        fontsize=12,
        fontweight="bold",
        color=SLATE_TEXT,
        pad=10,
    )

    handles = [bars1, bars2]
    legend_labels = ["Duration (min)", "Calories (kcal)"]
    ax1.legend(handles, legend_labels, loc="upper left", frameon=True, fontsize=8.5)

    fig.tight_layout()
    return fig


def create_dashboard_weekly_chart(activities):
    """Compact weekly summary chart displayed on the Dashboard screen."""
    summary = calculate_summary(activities)
    weekly = summary["weekly_performance"][-6:]
    if not weekly:
        return _make_empty_figure("Weekly Activity Overview", "Add activities to see your weekly chart.")

    labels = [w["week"] for w in weekly]
    durations = [w["duration_minutes"] for w in weekly]

    fig = Figure(figsize=(5.5, 2.8), dpi=95, facecolor="white")
    ax = fig.add_subplot(111)
    bars = ax.bar(labels, durations, color=PRIMARY_BLUE, width=0.5)
    _style_axis(ax, "Weekly Exercise Minutes", "Week", "Minutes")
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{height:.0f}m",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 2),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7.5,
            color=SLATE_TEXT,
        )

    fig.tight_layout()
    return fig


CHART_CATALOG = {
    "daily_steps": ("Daily Steps Chart", create_daily_steps_chart),
    "weekly_duration": ("Weekly Exercise Duration Chart", create_weekly_duration_chart),
    "monthly_walking_distance": ("Monthly Walking Distance Chart", create_monthly_walking_distance_chart),
    "calories_burned": ("Calories Burned Chart", create_calories_burned_chart),
    "activity_distribution": ("Activity Type Distribution Pie Chart", create_activity_distribution_pie_chart),
    "daily_comparison": ("Daily Activity Comparison Chart", create_daily_comparison_chart),
}


def save_single_chart(activities, chart_key, charts_dir=CHARTS_DIR):
    """Create and save one chart as a PNG image in charts_dir."""
    ensure_directories()
    os.makedirs(charts_dir, exist_ok=True)

    if chart_key not in CHART_CATALOG:
        return False, f"Unknown chart key: {chart_key}"

    _, chart_func = CHART_CATALOG[chart_key]
    fig = chart_func(activities)
    file_path = os.path.join(charts_dir, f"{chart_key}.png")
    try:
        fig.savefig(file_path, dpi=150, bbox_inches="tight")
        return True, file_path
    except OSError as error:
        return False, f"Could not save chart '{chart_key}': {error}"


def generate_charts(activities, charts_dir=CHARTS_DIR):
    """
    Generate and save all 6 charts as PNG files in charts_dir.
    Returns (success, saved_file_paths, error_messages).
    """
    ensure_directories()
    os.makedirs(charts_dir, exist_ok=True)

    saved_paths = []
    errors = []

    for chart_key in CHART_CATALOG:
        ok, result = save_single_chart(activities, chart_key, charts_dir=charts_dir)
        if ok:
            saved_paths.append(result)
        else:
            errors.append(result)

    return len(errors) == 0, saved_paths, errors
