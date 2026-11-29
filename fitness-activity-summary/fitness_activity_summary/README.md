# Fitness Activity Summary (DataSpark Challenge Project #34)

## 1. Project Introduction

**Fitness Activity Summary** is an offline Python desktop application built for tracking, managing, analyzing, and visualizing daily walking and exercise activities. It features a clean **Tkinter Graphical User Interface (GUI)** as the primary interface, along with an **interactive menu-driven Terminal Interface (CLI)**—both powered by the exact same beginner-friendly backend modules and local storage files.

This project is designed for first-year B.Tech CSE students: every module uses simple functions, basic lists and dictionaries, loops, conditional checks, and Python's built-in libraries (`csv`, `json`, `datetime`, `unittest`, `tkinter`) alongside `matplotlib` for charts.

---

## 2. Project Objectives

- Record daily walking and exercise activities with automatic Activity ID generation.
- Validate all inputs safely (preventing blank required fields, negative numbers, letters in numeric fields, invalid dates, and duplicate IDs).
- Persist all records offline in both **CSV** (`data/activities.csv`) and **JSON** (`data/activities.json`).
- Search, filter, and sort activities by ID, activity type, date, date range, duration, distance, calories, or steps.
- Compute summary statistics, weekly/monthly performance, and simple rule-based fitness insights.
- Display 6 Matplotlib charts inside the GUI and export them as PNG images into `charts/`.
- Export structured fitness reports in CSV, JSON, Markdown, and Plain-Text formats into `reports/`.
- Import external CSV datasets with row-by-row validation and rejection reporting.

---

## 3. Technologies Used

- **Python 3.10+** — Core programming language
- **Tkinter (`tkinter`, `ttk`)** — Desktop graphical user interface (built-in)
- **CSV (`csv`)** — Activity persistence and dataset import/export (built-in)
- **JSON (`json`)** — Structured local storage and report export (built-in)
- **Matplotlib (`matplotlib`)** — Embedded GUI charts and PNG chart exports
- **Datetime (`datetime`)** — Date validation, ISO week, and monthly grouping (built-in)
- **Unittest (`unittest`)** — Automated unit testing (built-in)

> **100% Offline:** No cloud databases, no paid APIs, and no internet connection are required.

---

## 4. Features

- **Dashboard Screen:** Current date, 5 summary KPI cards (Total Activities, Total Distance, Total Duration, Calories Burned, Total Steps), compact weekly chart, and recent activities table.
- **Add New Activity:** Auto-generated Activity ID (`ACT-001`, `ACT-002`, ...), date, 6 activity types (`Walking`, `Running`, `Cycling`, `Gym`, `Yoga`, `Other`), optional distance/steps, notes, validation, and unusual-value warnings.
- **View All Activities:** Scrollable `ttk.Treeview` table, double-click row inspection, refresh, and delete with confirmation.
- **Search & Filter:** Filter by ID, type, exact date, start/end dates, and sort by date, duration, distance, calories, or steps.
- **Fitness Analytics:** Total walking distance, averages, most frequent activity, most active day, weekly & monthly tables, and rule-based insights.
- **Charts & Visualization:** 6 real-data Matplotlib charts (Daily Steps, Weekly Duration, Monthly Walking Distance, Calories Burned, Activity Distribution Pie, Daily Comparison) with single or batch PNG export.
- **Reports & Export:** Preview and export reports in CSV, JSON, Markdown (`.md`), and Plain Text (`.txt`).
- **CSV Import:** Import datasets via file dialog, validate required columns and rows, prevent duplicate IDs, and view exact rejected row numbers and reasons.
- **Sample Dataset Distinction:** Pre-loaded sample records use `SMP-NNN` IDs and are labeled `Sample` so they are never confused with `User` entries.

---

## 5. Folder Structure & File Responsibilities

```text
fitness_activity_summary/
│
├── main.py                     # Main entry point (launches Tkinter GUI; supports --cli flag)
├── cli.py                      # Interactive menu-driven terminal interface
├── requirements.txt            # Python package requirement (matplotlib)
├── README.md                   # Complete documentation and usage guide
│
├── modules/
│   ├── __init__.py             # Marks modules/ as a Python package
│   ├── validation.py           # Validates inputs, dates, numbers, and unusual-value thresholds
│   ├── storage.py              # Reads/writes CSV & JSON files and recovers from corrupted files
│   ├── activity.py             # add_activity(), view_activities(), delete, search, CSV import
│   ├── analytics.py            # calculate_summary() and simple fitness insights
│   ├── charts.py               # 6 Matplotlib charts + dashboard chart + PNG saving
│   ├── reports.py              # Builds & exports CSV, JSON, Markdown, and TXT reports
│   └── gui.py                  # Modern Tkinter dashboard with all 8 screens
│
├── data/
│   ├── activities.csv          # Active local CSV database (auto-created if missing)
│   ├── activities.json         # Active local JSON database (auto-created if missing)
│   └── sample_data.csv         # 43-row test CSV (38 valid/boundary rows + 5 invalid test rows)
│
├── charts/                     # Saved PNG chart images
├── reports/                    # Exported CSV, JSON, MD, and TXT reports
│
└── tests/
    ├── test_validation.py      # Unit tests for validation & threshold warnings
    ├── test_storage.py         # Unit tests for CSV/JSON save/load, recovery, search, import
    └── test_analytics.py       # Unit tests for analytics calculations & report exports
```

---

## 6. Installation Instructions (Windows 10 / Windows 11 & VS Code)

1. **Install Python 3.10 or newer** from [python.org](https://www.python.org/downloads/).
   - During Windows installation, check **"Add python.exe to PATH"** and ensure **tcl/tk and IDLE** is enabled (enabled by default).
2. **Open the project folder** (`fitness_activity_summary`) in **VS Code** (`File -> Open Folder...`).
3. **Open the VS Code Terminal** (`Ctrl + ~` or `Terminal -> New Terminal`).
4. **Install Matplotlib:**
   ```bash
   pip install -r requirements.txt
   ```
   *(If `pip` is not recognized on Windows, run `python -m pip install -r requirements.txt`.)*

---

## 7. How to Run the Application

Make sure your terminal is inside the `fitness_activity_summary` folder:

```bash
cd fitness_activity_summary
```

### Run the Desktop GUI (Primary Demonstration Mode)
```bash
python main.py
```

### Run the Terminal Interface (CLI Mode)
```bash
python cli.py
```
*(Or `python main.py --cli`)*

---

## 8. How to Use the GUI

1. **Dashboard:** View overall totals, recent activity records, and your weekly exercise minutes chart. Double-click any table row to see full activity notes.
2. **Add Activity:** Enter the date (`YYYY-MM-DD`), select an activity type, enter duration and calories (distance & steps are optional), and click **Save Activity**.
3. **View Activities:** Browse all records, click **Refresh Table**, or select a row and click **Delete Selected**.
4. **Search & Filter:** Filter by ID, type, exact date, or date range and sort results by duration, distance, calories, or steps.
5. **Fitness Analytics:** View detailed averages, most active day, weekly/monthly performance tables, and fitness insights.
6. **Charts & Visuals:** Switch between all 6 Matplotlib charts and save individual or all charts as PNG images in `charts/`.
7. **Reports & Export:** Choose a date range and format (`CSV`, `JSON`, `Markdown`, or `Plain Text`), preview it, and export it to `reports/`.
8. **Import CSV:** Click **Browse & Import CSV File** (or **Test Import with data/sample_data.csv**) to see valid imports and rejected row reasons.

---

## 9. How to Use the Terminal Interface

When running `python cli.py`, select options `1` to `7`:
1. **Add Activity** — Enter activity details step-by-step.
2. **View Activities** — Print all saved records and optionally delete by ID.
3. **Search Activities** — Filter by ID, type, date range, and sort order.
4. **Fitness Summary** — Print analytics totals, averages, and insights.
5. **Generate Charts** — Save all 6 Matplotlib PNG charts into `charts/`.
6. **Export Reports** — Export a CSV, JSON, Markdown, or TXT report into `reports/`.
7. **Exit** — Close the CLI safely (all data remains saved in `data/`).

---

## 10. How to Run Unit Tests

From inside `fitness_activity_summary`, run all automated `unittest` suites:

```bash
python -m unittest discover -s tests -v
```

You can also run individual test files:
```bash
python tests/test_validation.py
python tests/test_storage.py
python tests/test_analytics.py
```

---

## 11. Capturing Screenshots for Your College Demonstration

To prepare screenshots for your project report or presentation:
1. Run `python main.py` on Windows 10/11.
2. Press `Win + Shift + S` (Snipping Tool) to capture:
   - **Dashboard Screen** showing KPI cards and weekly chart.
   - **Add Activity Screen** with a sample entry and success popup.
   - **Charts & Visuals Screen** showing the Daily Steps and Activity Distribution Pie charts.
   - **Fitness Analytics Screen** showing weekly/monthly tables and insights.
   - **Import CSV Screen** after testing `data/sample_data.csv` showing imported count + 5 rejected validation test rows.
   - **Terminal CLI** running `python cli.py` showing option `4` (Fitness Summary).

> **Disclaimer:** Calorie, step, and fitness summaries calculated by this application are personal tracking estimates and are not medically accurate measurements.
