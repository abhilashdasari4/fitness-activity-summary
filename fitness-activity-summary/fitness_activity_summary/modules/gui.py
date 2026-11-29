"""
gui.py
------
Beginner-friendly, modern Tkinter desktop GUI for Fitness Activity Summary.
Uses simple functions and a shared state dictionary so first-year students
can easily read, understand, and customize every screen.
"""

from datetime import datetime
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from modules.activity import (
    add_activity,
    delete_activity,
    generate_next_id,
    import_activities_from_csv,
    search_activity,
    view_activities,
)
from modules.analytics import calculate_summary, generate_fitness_insights
from modules.charts import (
    CHART_CATALOG,
    create_dashboard_weekly_chart,
    generate_charts,
    save_single_chart,
)
from modules.reports import build_report_data, export_report
from modules.storage import (
    CHARTS_DIR,
    DEFAULT_CSV_PATH,
    DEFAULT_JSON_PATH,
    REPORTS_DIR,
    SAMPLE_CSV_PATH,
    load_activities,
)
from modules.validation import DISCLAIMER_TEXT, VALID_ACTIVITY_TYPES, validate_activity_input

# Light theme palette with Blue & Green fitness accents
BG_APP = "#F4F7FB"
BG_SIDEBAR = "#0F2942"
BG_SIDEBAR_ACTIVE = "#1D6FE8"
BG_SIDEBAR_HOVER = "#183B5E"
BG_CARD = "#FFFFFF"
BORDER_CARD = "#DCE5F2"
TEXT_DARK = "#1E293B"
TEXT_MUTED = "#64748B"
PRIMARY_BLUE = "#1D6FE8"
PRIMARY_BLUE_DARK = "#1557B8"
ACCENT_GREEN = "#16A34A"
ACCENT_GREEN_DARK = "#15803D"
WARNING_AMBER = "#D97706"
DANGER_RED = "#DC2626"

FONT_FAMILY = "Segoe UI"


def launch_gui():
    """Initialize and run the Fitness Activity Summary desktop application."""
    root = tk.Tk()
    root.title("Fitness Activity Summary - DataSpark Project #34")
    root.geometry("1220x760")
    root.minsize(1020, 660)
    root.configure(bg=BG_APP)

    # Load saved activities from CSV/JSON at startup
    activities, startup_warnings = load_activities(DEFAULT_CSV_PATH, DEFAULT_JSON_PATH)

    # Shared application state dictionary (easy for beginners to follow)
    state = {
        "root": root,
        "activities": activities,
        "current_screen": "dashboard",
        "nav_buttons": {},
        "content_frame": None,
        "header_title_var": tk.StringVar(value="Dashboard"),
        "header_stats_var": tk.StringVar(value=""),
        "status_var": tk.StringVar(value="Ready - Offline storage connected (data/activities.csv & .json)"),
        "active_chart_key": "daily_steps",
    }

    configure_ttk_styles()
    build_layout(state)
    update_header_badge(state)
    show_screen(state, "dashboard")

    # Show any startup warnings (e.g., empty history or recovered corrupted JSON)
    if startup_warnings:
        root.after(
            300,
            lambda: messagebox.showwarning(
                "Startup Notification",
                "\n".join(startup_warnings),
            ),
        )

    root.mainloop()


def configure_ttk_styles():
    """Configure modern Treeview, Combobox, and Scrollbar styles."""
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "Fitness.Treeview",
        background=BG_CARD,
        foreground=TEXT_DARK,
        fieldbackground=BG_CARD,
        rowheight=28,
        font=(FONT_FAMILY, 9),
        borderwidth=0,
    )
    style.configure(
        "Fitness.Treeview.Heading",
        background="#EAF1FB",
        foreground=BG_SIDEBAR,
        font=(FONT_FAMILY, 9, "bold"),
        relief="flat",
        padding=(6, 6),
    )
    style.map(
        "Fitness.Treeview",
        background=[("selected", "#DBEAFE")],
        foreground=[("selected", BG_SIDEBAR)],
    )


def build_layout(state):
    """Build the persistent Sidebar, Top Header, Main Content Area, and Status Bar."""
    root = state["root"]
    root.grid_columnconfigure(1, weight=1)
    root.grid_rowconfigure(1, weight=1)

    # --- Sidebar Navigation (Left Column) ---
    sidebar = tk.Frame(root, bg=BG_SIDEBAR, width=230)
    sidebar.grid(row=0, column=0, rowspan=3, sticky="ns")
    sidebar.grid_propagate(False)

    brand_box = tk.Frame(sidebar, bg=BG_SIDEBAR, pady=20, padx=16)
    brand_box.pack(fill="x")
    tk.Label(
        brand_box,
        text="🏃 Fitness Summary",
        bg=BG_SIDEBAR,
        fg="white",
        font=(FONT_FAMILY, 14, "bold"),
        anchor="w",
    ).pack(fill="x")
    tk.Label(
        brand_box,
        text="DataSpark Challenge #34",
        bg=BG_SIDEBAR,
        fg="#93C5FD",
        font=(FONT_FAMILY, 9),
        anchor="w",
    ).pack(fill="x", pady=(2, 0))

    tk.Frame(sidebar, bg="#1E3A5F", height=1).pack(fill="x", padx=14, pady=(0, 12))

    nav_items = [
        ("dashboard", "🏠  Dashboard"),
        ("add", "➕  Add Activity"),
        ("view", "📋  View Activities"),
        ("search", "🔍  Search & Filter"),
        ("analytics", "📊  Fitness Analytics"),
        ("charts", "📈  Charts & Visuals"),
        ("reports", "📄  Reports & Export"),
        ("import", "📥  Import CSV"),
    ]

    for key, label in nav_items:
        btn = tk.Button(
            sidebar,
            text=label,
            anchor="w",
            padx=18,
            pady=11,
            bg=BG_SIDEBAR,
            fg="#E2E8F0",
            activebackground=BG_SIDEBAR_HOVER,
            activeforeground="white",
            bd=0,
            relief="flat",
            font=(FONT_FAMILY, 10),
            cursor="hand2",
            command=lambda k=key: show_screen(state, k),
        )
        btn.pack(fill="x", padx=10, pady=2)
        state["nav_buttons"][key] = btn

    # Offline badge at bottom of sidebar
    footer_box = tk.Frame(sidebar, bg="#133352", padx=12, pady=10)
    footer_box.pack(side="bottom", fill="x", padx=12, pady=14)
    tk.Label(
        footer_box,
        text="● Offline Mode Active",
        bg="#133352",
        fg="#4ADE80",
        font=(FONT_FAMILY, 9, "bold"),
        anchor="w",
    ).pack(fill="x")
    tk.Label(
        footer_box,
        text="Saved locally in CSV & JSON",
        bg="#133352",
        fg="#CBD5E1",
        font=(FONT_FAMILY, 8),
        anchor="w",
    ).pack(fill="x")

    # --- Top Header Bar ---
    header = tk.Frame(root, bg=BG_CARD, height=64, highlightbackground=BORDER_CARD, highlightthickness=1)
    header.grid(row=0, column=1, sticky="ew")
    header.grid_propagate(False)

    tk.Label(
        header,
        textvariable=state["header_title_var"],
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 15, "bold"),
    ).pack(side="left", padx=22, pady=14)

    right_header = tk.Frame(header, bg=BG_CARD)
    right_header.pack(side="right", padx=22)

    today_str = datetime.now().strftime("%A, %d %b %Y")
    tk.Label(
        right_header,
        text=f"📅 {today_str}",
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
    ).pack(anchor="e")

    tk.Label(
        right_header,
        textvariable=state["header_stats_var"],
        bg=BG_CARD,
        fg=PRIMARY_BLUE,
        font=(FONT_FAMILY, 9, "bold"),
    ).pack(anchor="e")

    # --- Main Content Container ---
    content_frame = tk.Frame(root, bg=BG_APP)
    content_frame.grid(row=1, column=1, sticky="nsew", padx=18, pady=14)
    state["content_frame"] = content_frame

    # --- Bottom Status Bar ---
    status_bar = tk.Frame(root, bg="#EAF0F8", height=28)
    status_bar.grid(row=2, column=1, sticky="ew")
    tk.Label(
        status_bar,
        textvariable=state["status_var"],
        bg="#EAF0F8",
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 8),
        anchor="w",
    ).pack(side="left", padx=14, pady=4)


def update_header_badge(state):
    """Refresh total, sample, and user record counts in the top header."""
    activities = state["activities"]
    total = len(activities)
    sample_count = sum(1 for item in activities if item.get("is_sample"))
    user_count = total - sample_count
    state["header_stats_var"].set(
        f"Records: {total}  (User: {user_count} | Sample: {sample_count})"
    )


def set_status(state, message):
    """Update the bottom status bar text."""
    state["status_var"].set(message)


def clear_content(state):
    """Clear the main content frame before drawing a new screen."""
    frame = state["content_frame"]
    for child in frame.winfo_children():
        child.destroy()


def show_screen(state, screen_key):
    """Switch active sidebar button and render the selected screen."""
    state["current_screen"] = screen_key

    for key, btn in state["nav_buttons"].items():
        if key == screen_key:
            btn.configure(bg=BG_SIDEBAR_ACTIVE, fg="white", font=(FONT_FAMILY, 10, "bold"))
        else:
            btn.configure(bg=BG_SIDEBAR, fg="#E2E8F0", font=(FONT_FAMILY, 10))

    clear_content(state)
    update_header_badge(state)

    screen_titles = {
        "dashboard": "Fitness Activity Summary - Dashboard",
        "add": "Add New Activity",
        "view": "All Recorded Activities",
        "search": "Search & Filter Activities",
        "analytics": "Fitness Analytics & Insights",
        "charts": "Charts & Visualizations",
        "reports": "Generate Reports & Export",
        "import": "Import CSV Dataset",
    }
    state["header_title_var"].set(screen_titles.get(screen_key, "Fitness Activity Summary"))

    if screen_key == "dashboard":
        render_dashboard_screen(state)
    elif screen_key == "add":
        render_add_activity_screen(state)
    elif screen_key == "view":
        render_view_activities_screen(state)
    elif screen_key == "search":
        render_search_screen(state)
    elif screen_key == "analytics":
        render_analytics_screen(state)
    elif screen_key == "charts":
        render_charts_screen(state)
    elif screen_key == "reports":
        render_reports_screen(state)
    elif screen_key == "import":
        render_import_screen(state)


def create_stat_card(parent, title, value, subtitle, accent_color):
    """Create a clean card widget with a top colored accent bar."""
    card = tk.Frame(parent, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
    strip = tk.Frame(card, bg=accent_color, height=4)
    strip.pack(fill="x")

    body = tk.Frame(card, bg=BG_CARD, padx=14, pady=12)
    body.pack(fill="both", expand=True)

    tk.Label(
        body,
        text=title,
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 9, "bold"),
        anchor="w",
    ).pack(fill="x")

    tk.Label(
        body,
        text=value,
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 17, "bold"),
        anchor="w",
    ).pack(fill="x", pady=(4, 2))

    tk.Label(
        body,
        text=subtitle,
        bg=BG_CARD,
        fg=accent_color,
        font=(FONT_FAMILY, 8),
        anchor="w",
    ).pack(fill="x")
    return card


def create_activity_treeview(parent, columns_config):
    """Create a reusable scrollable ttk.Treeview for activity tables."""
    container = tk.Frame(parent, bg=BG_CARD)
    container.grid_rowconfigure(0, weight=1)
    container.grid_columnconfigure(0, weight=1)

    col_ids = [col[0] for col in columns_config]
    tree = ttk.Treeview(
        container,
        columns=col_ids,
        show="headings",
        style="Fitness.Treeview",
        selectmode="browse",
    )

    for col_id, heading, width, anchor in columns_config:
        tree.heading(col_id, text=heading)
        tree.column(col_id, width=width, anchor=anchor, minwidth=60)

    y_scroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    x_scroll = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

    tree.grid(row=0, column=0, sticky="nsew")
    y_scroll.grid(row=0, column=1, sticky="ns")
    x_scroll.grid(row=1, column=0, sticky="ew")

    tree.tag_configure("sample_row", background="#F8FAFC", foreground="#475569")
    tree.tag_configure("user_row", background="#FFFFFF", foreground=TEXT_DARK)
    return container, tree


def populate_activity_tree(tree, records, include_notes=False):
    """Fill a Treeview with formatted activity rows."""
    for item_id in tree.get_children():
        tree.delete(item_id)

    for act in records:
        source_label = "Sample" if act.get("is_sample") else "User"
        tag = "sample_row" if act.get("is_sample") else "user_row"
        if include_notes:
            values = (
                act.get("activity_id", ""),
                act.get("date", ""),
                act.get("activity_type", ""),
                f"{act.get('duration_minutes', 0.0):.1f}",
                f"{act.get('distance_km', 0.0):.2f}",
                f"{act.get('steps', 0):,}",
                f"{act.get('calories', 0.0):.1f}",
                act.get("notes", ""),
                source_label,
            )
        else:
            values = (
                act.get("activity_id", ""),
                act.get("date", ""),
                act.get("activity_type", ""),
                f"{act.get('duration_minutes', 0.0):.1f}",
                f"{act.get('distance_km', 0.0):.2f}",
                f"{act.get('steps', 0):,}",
                f"{act.get('calories', 0.0):.1f}",
                source_label,
            )
        tree.insert("", "end", values=values, tags=(tag,))


def bind_tree_details_popup(tree, activities_getter):
    """Double-clicking a table row opens a simple detail window with full notes."""
    def on_double_click(event):
        selected = tree.selection()
        if not selected:
            return
        values = tree.item(selected[0], "values")
        if not values:
            return
        act_id = values[0]
        for item in activities_getter():
            if item.get("activity_id") == act_id:
                source = "Sample Dataset" if item.get("is_sample") else "User Entry"
                details = (
                    f"Activity ID: {item['activity_id']}\n"
                    f"Source: {source}\n"
                    f"Date: {item['date']}\n"
                    f"Type: {item['activity_type']}\n"
                    f"Duration: {item['duration_minutes']:.1f} minutes\n"
                    f"Distance: {item['distance_km']:.2f} km\n"
                    f"Steps: {item['steps']:,}\n"
                    f"Calories: {item['calories']:.1f} kcal\n"
                    f"Notes: {item.get('notes') or '(none)'}"
                )
                messagebox.showinfo(f"Activity Details - {act_id}", details)
                break

    tree.bind("<Double-1>", on_double_click)


# =====================================================================
# SCREEN A: WELCOME / DASHBOARD
# =====================================================================
def render_dashboard_screen(state):
    """Draw the Dashboard with 5 KPI cards, weekly chart, and recent activities."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(2, weight=1)

    summary = calculate_summary(state["activities"])

    # Welcome Banner + Quick Actions
    banner = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=18, pady=12)
    banner.grid(row=0, column=0, sticky="ew", pady=(0, 12))

    left_b = tk.Frame(banner, bg=BG_CARD)
    left_b.pack(side="left", fill="x", expand=True)
    tk.Label(
        left_b,
        text="Welcome to Fitness Activity Summary",
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 13, "bold"),
        anchor="w",
    ).pack(fill="x")
    tk.Label(
        left_b,
        text="Track daily walks, workouts, calories, and steps offline. Sample records are labeled [Sample].",
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
        anchor="w",
    ).pack(fill="x", pady=(2, 0))

    right_b = tk.Frame(banner, bg=BG_CARD)
    right_b.pack(side="right")
    tk.Button(
        right_b,
        text="➕ Add Activity",
        bg=PRIMARY_BLUE,
        fg="white",
        activebackground=PRIMARY_BLUE_DARK,
        activeforeground="white",
        bd=0,
        padx=14,
        pady=7,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=lambda: show_screen(state, "add"),
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        right_b,
        text="📊 View Analytics",
        bg=ACCENT_GREEN,
        fg="white",
        activebackground=ACCENT_GREEN_DARK,
        activeforeground="white",
        bd=0,
        padx=14,
        pady=7,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=lambda: show_screen(state, "analytics"),
    ).pack(side="left")

    # 5 Summary KPI Cards
    cards_row = tk.Frame(frame, bg=BG_APP)
    cards_row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
    for i in range(5):
        cards_row.grid_columnconfigure(i, weight=1, uniform="kpi")

    cards_data = [
        ("TOTAL ACTIVITIES", str(summary["total_activities"]), f"{summary['active_days_count']} active days", PRIMARY_BLUE),
        ("TOTAL DISTANCE", f"{summary['total_distance_km']:.1f} km", f"Walking: {summary['total_walking_distance_km']:.1f} km", ACCENT_GREEN),
        ("TOTAL DURATION", f"{summary['total_duration_minutes']:.0f} min", f"Avg: {summary['avg_duration_minutes']:.1f} min/session", "#0D9488"),
        ("CALORIES BURNED", f"{summary['total_calories']:,.0f} kcal", "Personal estimate", "#EA580C"),
        ("TOTAL STEPS", f"{summary['total_steps']:,}", f"Avg: {summary['avg_daily_steps']:,.0f}/day", "#6366F1"),
    ]

    for idx, (title, val, sub, color) in enumerate(cards_data):
        pad_right = 0 if idx == 4 else 10
        card = create_stat_card(cards_row, title, val, sub, color)
        card.grid(row=0, column=idx, sticky="nsew", padx=(0, pad_right))

    # Lower Split: Small Weekly Chart (Left) + Recent Activities (Right)
    lower = tk.Frame(frame, bg=BG_APP)
    lower.grid(row=2, column=0, sticky="nsew")
    lower.grid_columnconfigure(0, weight=5)
    lower.grid_columnconfigure(1, weight=6)
    lower.grid_rowconfigure(0, weight=1)

    chart_card = tk.Frame(lower, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=10, pady=10)
    chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    tk.Label(
        chart_card,
        text="Weekly Activity Chart",
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 11, "bold"),
        anchor="w",
    ).pack(fill="x", padx=4, pady=(0, 6))

    fig = create_dashboard_weekly_chart(state["activities"])
    canvas = FigureCanvasTkAgg(fig, master=chart_card)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    recent_card = tk.Frame(lower, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=10)
    recent_card.grid(row=0, column=1, sticky="nsew")
    recent_card.grid_rowconfigure(1, weight=1)
    recent_card.grid_columnconfigure(0, weight=1)

    recent_header = tk.Frame(recent_card, bg=BG_CARD)
    recent_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    tk.Label(
        recent_header,
        text="Recent Activity Records (Double-click row for details)",
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 11, "bold"),
    ).pack(side="left")
    tk.Button(
        recent_header,
        text="View All →",
        bg="#EFF6FF",
        fg=PRIMARY_BLUE,
        bd=0,
        padx=10,
        pady=4,
        font=(FONT_FAMILY, 8, "bold"),
        cursor="hand2",
        command=lambda: show_screen(state, "view"),
    ).pack(side="right")

    cols = [
        ("id", "ID", 78, "center"),
        ("date", "Date", 88, "center"),
        ("type", "Type", 78, "center"),
        ("dur", "Min", 55, "e"),
        ("dist", "Km", 55, "e"),
        ("steps", "Steps", 68, "e"),
        ("cal", "Kcal", 60, "e"),
        ("source", "Source", 64, "center"),
    ]
    tree_box, tree = create_activity_treeview(recent_card, cols)
    tree_box.grid(row=1, column=0, sticky="nsew")
    recent_records = view_activities(state["activities"], newest_first=True)[:8]
    populate_activity_tree(tree, recent_records, include_notes=False)
    bind_tree_details_popup(tree, lambda: state["activities"])

    # Disclaimer footer
    tk.Label(
        frame,
        text=DISCLAIMER_TEXT,
        bg=BG_APP,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 8, "italic"),
        anchor="w",
    ).grid(row=3, column=0, sticky="ew", pady=(8, 0))


# =====================================================================
# SCREEN B: ADD NEW ACTIVITY
# =====================================================================
def render_add_activity_screen(state):
    """Draw the Add New Activity form with validation and clear warnings."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)

    card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=24, pady=20)
    card.grid(row=0, column=0, sticky="nsew")
    card.grid_columnconfigure(1, weight=1)
    card.grid_columnconfigure(3, weight=1)

    tk.Label(
        card,
        text="Record a Walking or Exercise Activity",
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 13, "bold"),
        anchor="w",
    ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 4))

    tk.Label(
        card,
        text="Fields marked with * are mandatory. Distance and steps are optional when not applicable (e.g., Yoga or Gym).",
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
        anchor="w",
    ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 16))

    id_var = tk.StringVar(value=generate_next_id(state["activities"]))
    date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
    type_var = tk.StringVar(value=VALID_ACTIVITY_TYPES[0])
    duration_var = tk.StringVar()
    distance_var = tk.StringVar()
    steps_var = tk.StringVar()
    calories_var = tk.StringVar()

    def make_label(text, row, col):
        tk.Label(
            card,
            text=text,
            bg=BG_CARD,
            fg=TEXT_DARK,
            font=(FONT_FAMILY, 9, "bold"),
            anchor="w",
        ).grid(row=row, column=col, sticky="w", padx=(0, 10), pady=8)

    # Row 2: Activity ID & Date
    make_label("Activity ID * (Auto)", 2, 0)
    id_entry = tk.Entry(
        card,
        textvariable=id_var,
        font=(FONT_FAMILY, 10),
        bg="#F1F5F9",
        fg=TEXT_DARK,
        relief="solid",
        bd=1,
    )
    id_entry.grid(row=2, column=1, sticky="ew", padx=(0, 24), pady=8, ipady=4)

    make_label("Activity Date * (YYYY-MM-DD)", 2, 2)
    date_entry = tk.Entry(card, textvariable=date_var, font=(FONT_FAMILY, 10), relief="solid", bd=1)
    date_entry.grid(row=2, column=3, sticky="ew", pady=8, ipady=4)

    # Row 3: Activity Type & Duration
    make_label("Activity Type *", 3, 0)
    type_combo = ttk.Combobox(
        card,
        textvariable=type_var,
        values=VALID_ACTIVITY_TYPES,
        state="readonly",
        font=(FONT_FAMILY, 10),
    )
    type_combo.grid(row=3, column=1, sticky="ew", padx=(0, 24), pady=8, ipady=3)

    make_label("Duration (minutes) *", 3, 2)
    duration_entry = tk.Entry(card, textvariable=duration_var, font=(FONT_FAMILY, 10), relief="solid", bd=1)
    duration_entry.grid(row=3, column=3, sticky="ew", pady=8, ipady=4)

    # Row 4: Distance & Steps
    make_label("Distance (km) [Optional]", 4, 0)
    distance_entry = tk.Entry(card, textvariable=distance_var, font=(FONT_FAMILY, 10), relief="solid", bd=1)
    distance_entry.grid(row=4, column=1, sticky="ew", padx=(0, 24), pady=8, ipady=4)

    make_label("Number of Steps [Optional]", 4, 2)
    steps_entry = tk.Entry(card, textvariable=steps_var, font=(FONT_FAMILY, 10), relief="solid", bd=1)
    steps_entry.grid(row=4, column=3, sticky="ew", pady=8, ipady=4)

    # Row 5: Calories Burned
    make_label("Calories Burned (kcal) *", 5, 0)
    calories_entry = tk.Entry(card, textvariable=calories_var, font=(FONT_FAMILY, 10), relief="solid", bd=1)
    calories_entry.grid(row=5, column=1, sticky="ew", padx=(0, 24), pady=8, ipady=4)

    # Row 6: Notes
    make_label("Additional Notes", 6, 0)
    notes_text = tk.Text(card, height=4, font=(FONT_FAMILY, 10), relief="solid", bd=1, wrap="word")
    notes_text.grid(row=6, column=1, columnspan=3, sticky="ew", pady=8)

    # Feedback area
    feedback_var = tk.StringVar(value="")
    feedback_label = tk.Label(
        card,
        textvariable=feedback_var,
        bg=BG_CARD,
        fg=DANGER_RED,
        font=(FONT_FAMILY, 9, "bold"),
        anchor="w",
        justify="left",
        wraplength=760,
    )
    feedback_label.grid(row=7, column=0, columnspan=4, sticky="w", pady=(8, 4))

    def clear_form():
        id_var.set(generate_next_id(state["activities"]))
        date_var.set(datetime.now().strftime("%Y-%m-%d"))
        type_var.set(VALID_ACTIVITY_TYPES[0])
        duration_var.set("")
        distance_var.set("")
        steps_var.set("")
        calories_var.set("")
        notes_text.delete("1.0", tk.END)
        feedback_var.set("")

    def handle_save():
        raw_data = {
            "activity_id": id_var.get().strip(),
            "date": date_var.get().strip(),
            "activity_type": type_var.get().strip(),
            "duration_minutes": duration_var.get().strip(),
            "distance_km": distance_var.get().strip(),
            "steps": steps_var.get().strip(),
            "calories": calories_var.get().strip(),
            "notes": notes_text.get("1.0", tk.END).strip(),
            "is_sample": False,
        }

        # Pre-check warnings for unusual values so user can confirm
        check = validate_activity_input(raw_data)
        if not check["is_valid"]:
            error_msg = "\n".join(check["errors"])
            feedback_label.configure(fg=DANGER_RED)
            feedback_var.set("Please fix the following errors:\n" + error_msg)
            messagebox.showerror("Invalid Activity Input", error_msg)
            return

        if check["warnings"]:
            warn_msg = "\n".join(check["warnings"]) + f"\n\n{DISCLAIMER_TEXT}\n\nDo you still want to save this activity?"
            proceed = messagebox.askyesno("Unusual Value Warning", warn_msg)
            if not proceed:
                feedback_label.configure(fg=WARNING_AMBER)
                feedback_var.set("Save cancelled so you can review the values.")
                return

        success, message, warnings, added = add_activity(
            state["activities"],
            raw_data,
            csv_path=DEFAULT_CSV_PATH,
            json_path=DEFAULT_JSON_PATH,
        )

        if not success:
            feedback_label.configure(fg=DANGER_RED)
            feedback_var.set(message)
            messagebox.showerror("Could Not Save Activity", message)
            return

        update_header_badge(state)
        set_status(state, f"Saved {added['activity_id']} ({added['activity_type']}) to CSV and JSON.")
        clear_form()
        feedback_label.configure(fg=ACCENT_GREEN)
        feedback_var.set(message)
        messagebox.showinfo("Success", message)

    # Buttons row
    btn_row = tk.Frame(card, bg=BG_CARD)
    btn_row.grid(row=8, column=0, columnspan=4, sticky="w", pady=(12, 6))

    tk.Button(
        btn_row,
        text="💾 Save Activity",
        bg=ACCENT_GREEN,
        fg="white",
        activebackground=ACCENT_GREEN_DARK,
        activeforeground="white",
        bd=0,
        padx=18,
        pady=9,
        font=(FONT_FAMILY, 10, "bold"),
        cursor="hand2",
        command=handle_save,
    ).pack(side="left", padx=(0, 12))

    tk.Button(
        btn_row,
        text="🧹 Clear Form",
        bg="#E2E8F0",
        fg=TEXT_DARK,
        activebackground="#CBD5E1",
        bd=0,
        padx=16,
        pady=9,
        font=(FONT_FAMILY, 10),
        cursor="hand2",
        command=clear_form,
    ).pack(side="left")

    tk.Label(
        card,
        text=DISCLAIMER_TEXT,
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 8, "italic"),
    ).grid(row=9, column=0, columnspan=4, sticky="w", pady=(10, 0))


# =====================================================================
# SCREEN C: VIEW ALL ACTIVITIES
# =====================================================================
def render_view_activities_screen(state):
    """Draw the full Activity Table with Refresh, Delete, and Details."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(1, weight=1)

    toolbar = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=14, pady=10)
    toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

    count_var = tk.StringVar()
    tk.Label(
        toolbar,
        textvariable=count_var,
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 10, "bold"),
    ).pack(side="left")

    table_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=12)
    table_card.grid(row=1, column=0, sticky="nsew")
    table_card.grid_rowconfigure(0, weight=1)
    table_card.grid_columnconfigure(0, weight=1)

    cols = [
        ("id", "ID", 85, "center"),
        ("date", "Date", 95, "center"),
        ("type", "Activity Type", 110, "center"),
        ("dur", "Duration (min)", 100, "e"),
        ("dist", "Distance (km)", 100, "e"),
        ("steps", "Steps", 90, "e"),
        ("cal", "Calories", 85, "e"),
        ("notes", "Notes", 240, "w"),
        ("source", "Source", 75, "center"),
    ]
    tree_box, tree = create_activity_treeview(table_card, cols)
    tree_box.grid(row=0, column=0, sticky="nsew")
    bind_tree_details_popup(tree, lambda: state["activities"])

    def refresh_table(reload_from_disk=False):
        if reload_from_disk:
            reloaded, warnings = load_activities(DEFAULT_CSV_PATH, DEFAULT_JSON_PATH)
            state["activities"] = reloaded
            if warnings:
                messagebox.showwarning("Storage Notice", "\n".join(warnings))
        records = view_activities(state["activities"], newest_first=True)
        populate_activity_tree(tree, records, include_notes=True)
        count_var.set(f"Showing {len(records)} saved activity records (double-click any row for details)")
        update_header_badge(state)
        set_status(state, f"Table refreshed: {len(records)} activities loaded.")

    def handle_delete():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an activity row from the table first.")
            return
        values = tree.item(selected[0], "values")
        act_id = values[0]
        act_date = values[1]
        act_type = values[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete activity '{act_id}' ({act_type} on {act_date})?\n"
            "This will update both CSV and JSON files.",
        )
        if not confirm:
            return

        ok, msg = delete_activity(
            state["activities"],
            act_id,
            csv_path=DEFAULT_CSV_PATH,
            json_path=DEFAULT_JSON_PATH,
        )
        if ok:
            refresh_table(reload_from_disk=False)
            set_status(state, msg)
            messagebox.showinfo("Deleted", msg)
        else:
            messagebox.showerror("Delete Failed", msg)

    tk.Button(
        toolbar,
        text="🗑️ Delete Selected",
        bg=DANGER_RED,
        fg="white",
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=handle_delete,
    ).pack(side="right", padx=(8, 0))

    tk.Button(
        toolbar,
        text="🔄 Refresh Table",
        bg=PRIMARY_BLUE,
        fg="white",
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=lambda: refresh_table(reload_from_disk=True),
    ).pack(side="right")

    refresh_table(reload_from_disk=False)


# =====================================================================
# SCREEN D: SEARCH & FILTER ACTIVITIES
# =====================================================================
def render_search_screen(state):
    """Draw Search and Filter controls + matching records table."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(1, weight=1)

    filter_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=16, pady=14)
    filter_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    for col in range(4):
        filter_card.grid_columnconfigure(col, weight=1)

    id_var = tk.StringVar()
    type_var = tk.StringVar(value="All")
    exact_date_var = tk.StringVar()
    start_date_var = tk.StringVar()
    end_date_var = tk.StringVar()
    sort_by_var = tk.StringVar(value="Date")
    sort_order_var = tk.StringVar(value="Descending")

    # Row 0 labels
    tk.Label(filter_card, text="Activity ID", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=0, column=0, sticky="w")
    tk.Label(filter_card, text="Activity Type", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=0, column=1, sticky="w")
    tk.Label(filter_card, text="Exact Date (YYYY-MM-DD)", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=0, column=2, sticky="w")
    tk.Label(filter_card, text="Sort By", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=0, column=3, sticky="w")

    tk.Entry(filter_card, textvariable=id_var, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=1, column=0, sticky="ew", padx=(0, 10), pady=(2, 10), ipady=3)
    ttk.Combobox(filter_card, textvariable=type_var, values=["All"] + VALID_ACTIVITY_TYPES, state="readonly", font=(FONT_FAMILY, 9)).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(2, 10))
    tk.Entry(filter_card, textvariable=exact_date_var, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=1, column=2, sticky="ew", padx=(0, 10), pady=(2, 10), ipady=3)
    ttk.Combobox(filter_card, textvariable=sort_by_var, values=["Date", "Duration", "Distance", "Calories", "Steps"], state="readonly", font=(FONT_FAMILY, 9)).grid(row=1, column=3, sticky="ew", pady=(2, 10))

    # Row 2 labels
    tk.Label(filter_card, text="Start Date (YYYY-MM-DD)", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=2, column=0, sticky="w")
    tk.Label(filter_card, text="End Date (YYYY-MM-DD)", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=2, column=1, sticky="w")
    tk.Label(filter_card, text="Sort Order", bg=BG_CARD, fg=TEXT_MUTED, font=(FONT_FAMILY, 8, "bold")).grid(row=2, column=2, sticky="w")

    tk.Entry(filter_card, textvariable=start_date_var, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=3, column=0, sticky="ew", padx=(0, 10), pady=(2, 4), ipady=3)
    tk.Entry(filter_card, textvariable=end_date_var, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=3, column=1, sticky="ew", padx=(0, 10), pady=(2, 4), ipady=3)
    ttk.Combobox(filter_card, textvariable=sort_order_var, values=["Descending", "Ascending"], state="readonly", font=(FONT_FAMILY, 9)).grid(row=3, column=2, sticky="ew", padx=(0, 10), pady=(2, 4))

    btn_box = tk.Frame(filter_card, bg=BG_CARD)
    btn_box.grid(row=3, column=3, sticky="ew", pady=(2, 4))

    # Results Table
    result_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=12)
    result_card.grid(row=1, column=0, sticky="nsew")
    result_card.grid_rowconfigure(1, weight=1)
    result_card.grid_columnconfigure(0, weight=1)

    result_count_var = tk.StringVar(value="")
    tk.Label(result_card, textvariable=result_count_var, bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").grid(row=0, column=0, sticky="ew", pady=(0, 8))

    cols = [
        ("id", "ID", 85, "center"),
        ("date", "Date", 95, "center"),
        ("type", "Activity Type", 110, "center"),
        ("dur", "Duration (min)", 100, "e"),
        ("dist", "Distance (km)", 100, "e"),
        ("steps", "Steps", 90, "e"),
        ("cal", "Calories", 85, "e"),
        ("notes", "Notes", 230, "w"),
        ("source", "Source", 75, "center"),
    ]
    tree_box, tree = create_activity_treeview(result_card, cols)
    tree_box.grid(row=1, column=0, sticky="nsew")
    bind_tree_details_popup(tree, lambda: state["activities"])

    def apply_filters():
        matches = search_activity(
            state["activities"],
            activity_id=id_var.get(),
            activity_type=type_var.get(),
            exact_date=exact_date_var.get(),
            start_date=start_date_var.get(),
            end_date=end_date_var.get(),
            sort_by=sort_by_var.get().lower(),
            descending=(sort_order_var.get() == "Descending"),
        )
        populate_activity_tree(tree, matches, include_notes=True)
        result_count_var.set(f"Matching Records Found: {len(matches)}")
        set_status(state, f"Search returned {len(matches)} matching activities.")

    def reset_filters():
        id_var.set("")
        type_var.set("All")
        exact_date_var.set("")
        start_date_var.set("")
        end_date_var.set("")
        sort_by_var.set("Date")
        sort_order_var.set("Descending")
        apply_filters()

    tk.Button(
        btn_box,
        text="🔍 Search",
        bg=PRIMARY_BLUE,
        fg="white",
        bd=0,
        padx=14,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=apply_filters,
    ).pack(side="left", padx=(0, 6))

    tk.Button(
        btn_box,
        text="Reset",
        bg="#E2E8F0",
        fg=TEXT_DARK,
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9),
        cursor="hand2",
        command=reset_filters,
    ).pack(side="left")

    apply_filters()


# =====================================================================
# SCREEN E: FITNESS ANALYTICS
# =====================================================================
def render_analytics_screen(state):
    """Display comprehensive fitness metrics, weekly/monthly tables, and insights."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=0, minsize=122)
    frame.grid_rowconfigure(1, weight=0, minsize=122)
    frame.grid_rowconfigure(2, weight=1, minsize=250)


    activities = state["activities"]
    summary = calculate_summary(activities)
    insights = generate_fitness_insights(activities, summary)

    # Row 0: 4 primary metric cards
    row0 = tk.Frame(frame, bg=BG_APP, height=112)
    row0.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    row0.grid_propagate(False)
    for i in range(4):
        row0.grid_columnconfigure(i, weight=1, uniform="a0")

    top_cards = [
        ("TOTAL ACTIVITIES", str(summary["total_activities"]), f"{summary['active_days_count']} active days", PRIMARY_BLUE),
        ("TOTAL WALKING DISTANCE", f"{summary['total_walking_distance_km']:.2f} km", f"All activities: {summary['total_distance_km']:.2f} km", ACCENT_GREEN),
        ("TOTAL EXERCISE DURATION", f"{summary['total_duration_minutes']:.1f} min", f"Avg session: {summary['avg_duration_minutes']:.1f} min", "#0D9488"),
        ("CALORIES & STEPS", f"{summary['total_calories']:,.0f} kcal", f"{summary['total_steps']:,} total steps", "#EA580C"),
    ]
    for idx, (t, v, s, c) in enumerate(top_cards):
        card = create_stat_card(row0, t, v, s, c)
        card.grid(row=0, column=idx, sticky="nsew", padx=(0, 0 if idx == 3 else 10))

    # Row 1: 4 secondary metric cards
    row1 = tk.Frame(frame, bg=BG_APP, height=112)
    row1.grid(row=1, column=0, sticky="ew", pady=(0, 10))
    row1.grid_propagate(False)
    for i in range(4):
        row1.grid_columnconfigure(i, weight=1, uniform="a1")

    sub_cards = [
        ("AVG EXERCISE DURATION", f"{summary['avg_duration_minutes']:.1f} min", "Per activity session", "#2563EB"),
        ("AVG DAILY STEPS", f"{summary['avg_daily_steps']:,.0f}", "Across active days", "#16A34A"),
        ("MOST FREQUENT ACTIVITY", summary["most_frequent_activity"], f"{summary['most_frequent_count']} sessions", "#0891B2"),
        ("MOST ACTIVE DAY", summary["most_active_day"], f"{summary['most_active_day_duration']:.0f} min | {summary['most_active_day_steps']:,} steps", "#7C3AED"),
    ]
    for idx, (t, v, s, c) in enumerate(sub_cards):
        card = create_stat_card(row1, t, v, s, c)
        card.grid(row=0, column=idx, sticky="nsew", padx=(0, 0 if idx == 3 else 10))

    # Row 2: Weekly Performance, Monthly Performance, and Simple Insights
    bottom = tk.Frame(frame, bg=BG_APP)
    bottom.grid(row=2, column=0, sticky="nsew")
    bottom.grid_columnconfigure(0, weight=1)
    bottom.grid_columnconfigure(1, weight=1)
    bottom.grid_columnconfigure(2, weight=1)
    bottom.grid_rowconfigure(0, weight=1)

    # Weekly Table
    weekly_card = tk.Frame(bottom, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=10, pady=10)
    weekly_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    weekly_card.grid_rowconfigure(1, weight=1)
    weekly_card.grid_columnconfigure(0, weight=1)
    tk.Label(weekly_card, text="Weekly Performance", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))

    w_cols = [
        ("week", "Week", 75, "center"),
        ("acts", "Acts", 45, "center"),
        ("dur", "Min", 60, "e"),
        ("dist", "Km", 55, "e"),
        ("steps", "Steps", 70, "e"),
    ]
    w_box, w_tree = create_activity_treeview(weekly_card, w_cols)
    w_box.grid(row=1, column=0, sticky="nsew")
    for w in reversed(summary["weekly_performance"]):
        w_tree.insert("", "end", values=(w["week"], w["activities"], f"{w['duration_minutes']:.0f}", f"{w['distance_km']:.1f}", f"{w['steps']:,}"))

    # Monthly Table
    monthly_card = tk.Frame(bottom, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=10, pady=10)
    monthly_card.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
    monthly_card.grid_rowconfigure(1, weight=1)
    monthly_card.grid_columnconfigure(0, weight=1)
    tk.Label(monthly_card, text="Monthly Performance", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))

    m_cols = [
        ("month", "Month", 75, "center"),
        ("acts", "Acts", 45, "center"),
        ("dur", "Min", 60, "e"),
        ("walk", "Walk km", 65, "e"),
        ("cal", "Kcal", 65, "e"),
    ]
    m_box, m_tree = create_activity_treeview(monthly_card, m_cols)
    m_box.grid(row=1, column=0, sticky="nsew")
    for m in reversed(summary["monthly_performance"]):
        m_tree.insert("", "end", values=(m["month"], m["activities"], f"{m['duration_minutes']:.0f}", f"{m['walking_distance_km']:.1f}", f"{m['calories']:.0f}"))

    # Insights Panel
    insights_card = tk.Frame(bottom, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=10)
    insights_card.grid(row=0, column=2, sticky="nsew")
    tk.Label(insights_card, text="Simple Fitness Insights", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").pack(fill="x", pady=(0, 6))

    insights_text = tk.Text(
        insights_card,
        bg="#F8FAFC",
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 9),
        wrap="word",
        relief="flat",
        padx=10,
        pady=10,
    )
    insights_text.pack(fill="both", expand=True)
    for idx, line in enumerate(insights, start=1):
        insights_text.insert(tk.END, f"{idx}. {line}\n\n")
    insights_text.insert(tk.END, f"Disclaimer: {DISCLAIMER_TEXT}")
    insights_text.configure(state="disabled")


# =====================================================================
# SCREEN F: CHARTS & VISUALIZATION
# =====================================================================
def render_charts_screen(state):
    """Display all 6 Matplotlib charts inside the GUI with PNG export."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(1, weight=1)

    controls = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=10)
    controls.grid(row=0, column=0, sticky="ew", pady=(0, 10))

    chart_canvas_holder = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=12)
    chart_canvas_holder.grid(row=1, column=0, sticky="nsew")

    chart_buttons = {}

    def draw_selected_chart(chart_key):
        state["active_chart_key"] = chart_key
        for k, btn in chart_buttons.items():
            if k == chart_key:
                btn.configure(bg=PRIMARY_BLUE, fg="white")
            else:
                btn.configure(bg="#EFF6FF", fg=TEXT_DARK)

        for widget in chart_canvas_holder.winfo_children():
            widget.destroy()

        title, chart_func = CHART_CATALOG[chart_key]
        fig = chart_func(state["activities"])
        canvas = FigureCanvasTkAgg(fig, master=chart_canvas_holder)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        set_status(state, f"Displaying: {title}")

    def handle_save_current():
        key = state["active_chart_key"]
        ok, result = save_single_chart(state["activities"], key, charts_dir=CHARTS_DIR)
        if ok:
            set_status(state, f"Chart saved to {result}")
            messagebox.showinfo("Chart Saved", f"Saved chart image to:\n{result}")
        else:
            messagebox.showerror("Save Error", result)

    def handle_save_all():
        ok, paths, errors = generate_charts(state["activities"], charts_dir=CHARTS_DIR)
        if ok:
            set_status(state, f"Saved all {len(paths)} charts to charts/ folder.")
            messagebox.showinfo(
                "All Charts Saved",
                f"Successfully saved {len(paths)} PNG charts inside:\n{CHARTS_DIR}",
            )
        else:
            messagebox.showerror("Chart Export Error", "\n".join(errors))

    # Row of 6 chart selector buttons
    selector_row = tk.Frame(controls, bg=BG_CARD)
    selector_row.pack(fill="x", pady=(0, 8))

    short_labels = {
        "daily_steps": "1. Daily Steps",
        "weekly_duration": "2. Weekly Duration",
        "monthly_walking_distance": "3. Monthly Walking",
        "calories_burned": "4. Calories Burned",
        "activity_distribution": "5. Activity Pie",
        "daily_comparison": "6. Daily Comparison",
    }

    for key in CHART_CATALOG:
        btn = tk.Button(
            selector_row,
            text=short_labels[key],
            bg="#EFF6FF",
            fg=TEXT_DARK,
            bd=0,
            padx=10,
            pady=6,
            font=(FONT_FAMILY, 9, "bold"),
            cursor="hand2",
            command=lambda k=key: draw_selected_chart(k),
        )
        btn.pack(side="left", padx=(0, 6))
        chart_buttons[key] = btn

    # Save buttons row
    save_row = tk.Frame(controls, bg=BG_CARD)
    save_row.pack(fill="x")
    tk.Button(
        save_row,
        text="💾 Save Current Chart (PNG)",
        bg=ACCENT_GREEN,
        fg="white",
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=handle_save_current,
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        save_row,
        text="📦 Save All 6 Charts to charts/",
        bg=BG_SIDEBAR,
        fg="white",
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=handle_save_all,
    ).pack(side="left")

    draw_selected_chart(state["active_chart_key"])


# =====================================================================
# SCREEN G: REPORTS & EXPORT
# =====================================================================
def render_reports_screen(state):
    """Allow previewing and exporting CSV, JSON, Markdown, and Plain-Text reports."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(1, weight=1)

    options_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=16, pady=14)
    options_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))

    start_var = tk.StringVar()
    end_var = tk.StringVar()
    format_var = tk.StringVar(value="Markdown (.md)")

    format_map = {
        "CSV (.csv)": "csv",
        "JSON (.json)": "json",
        "Markdown (.md)": "markdown",
        "Plain Text (.txt)": "txt",
    }

    tk.Label(options_card, text="Start Date (Optional YYYY-MM-DD):", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=0, sticky="w", padx=(0, 6))
    tk.Entry(options_card, textvariable=start_var, width=14, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=0, column=1, padx=(0, 14), ipady=3)

    tk.Label(options_card, text="End Date (Optional YYYY-MM-DD):", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=2, sticky="w", padx=(0, 6))
    tk.Entry(options_card, textvariable=end_var, width=14, font=(FONT_FAMILY, 9), relief="solid", bd=1).grid(row=0, column=3, padx=(0, 14), ipady=3)

    tk.Label(options_card, text="Format:", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=4, sticky="w", padx=(0, 6))
    ttk.Combobox(options_card, textvariable=format_var, values=list(format_map.keys()), state="readonly", width=16, font=(FONT_FAMILY, 9)).grid(row=0, column=5, padx=(0, 14))

    preview_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=14, pady=12)
    preview_card.grid(row=1, column=0, sticky="nsew")
    preview_card.grid_rowconfigure(1, weight=1)
    preview_card.grid_columnconfigure(0, weight=1)

    tk.Label(preview_card, text="Report Preview", bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))

    preview_text = tk.Text(preview_card, bg="#F8FAFC", fg=TEXT_DARK, font=("Consolas", 9), wrap="none", relief="solid", bd=1)
    y_scroll = ttk.Scrollbar(preview_card, orient="vertical", command=preview_text.yview)
    x_scroll = ttk.Scrollbar(preview_card, orient="horizontal", command=preview_text.xview)
    preview_text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

    preview_text.grid(row=1, column=0, sticky="nsew")
    y_scroll.grid(row=1, column=1, sticky="ns")
    x_scroll.grid(row=2, column=0, sticky="ew")

    def show_preview():
        ok, report_data, err = build_report_data(
            state["activities"],
            start_date=start_var.get().strip(),
            end_date=end_var.get().strip(),
        )
        if not ok:
            messagebox.showerror("Invalid Date Range", err)
            return

        from modules.reports import format_report_markdown, format_report_text
        import json as json_lib

        fmt_key = format_map[format_var.get()]
        if fmt_key == "markdown":
            content = format_report_markdown(report_data)
        elif fmt_key == "json":
            content = json_lib.dumps(report_data, indent=2)
        else:
            content = format_report_text(report_data)

        preview_text.configure(state="normal")
        preview_text.delete("1.0", tk.END)
        preview_text.insert(tk.END, content)
        preview_text.configure(state="disabled")
        set_status(state, "Generated report preview.")

    def handle_export():
        fmt_key = format_map[format_var.get()]
        ok, file_path_or_err, content = export_report(
            state["activities"],
            report_format=fmt_key,
            output_dir=REPORTS_DIR,
            start_date=start_var.get().strip(),
            end_date=end_var.get().strip(),
        )
        if not ok:
            messagebox.showerror("Export Failed", file_path_or_err)
            return

        preview_text.configure(state="normal")
        preview_text.delete("1.0", tk.END)
        preview_text.insert(tk.END, content)
        preview_text.configure(state="disabled")
        set_status(state, f"Report exported to {file_path_or_err}")
        messagebox.showinfo("Report Exported", f"Successfully saved report to:\n{file_path_or_err}")

    tk.Button(
        options_card,
        text="👁 Preview",
        bg=PRIMARY_BLUE,
        fg="white",
        bd=0,
        padx=12,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=show_preview,
    ).grid(row=0, column=6, padx=(0, 6))

    tk.Button(
        options_card,
        text="💾 Export Report",
        bg=ACCENT_GREEN,
        fg="white",
        bd=0,
        padx=14,
        pady=6,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=handle_export,
    ).grid(row=0, column=7)

    show_preview()


# =====================================================================
# SCREEN H: IMPORT DATASET
# =====================================================================
def render_import_screen(state):
    """Allow importing an existing CSV dataset with full row-by-row validation report."""
    frame = state["content_frame"]
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(1, weight=1)

    top_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=18, pady=16)
    top_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))

    tk.Label(
        top_card,
        text="Import Fitness Activities from CSV",
        bg=BG_CARD,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 12, "bold"),
        anchor="w",
    ).pack(fill="x")

    tk.Label(
        top_card,
        text=(
            "Required columns: activity_id, date, activity_type, duration_minutes, distance_km, steps, calories. "
            "Invalid rows and duplicate IDs are safely skipped and listed below."
        ),
        bg=BG_CARD,
        fg=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
        anchor="w",
    ).pack(fill="x", pady=(4, 12))

    summary_var = tk.StringVar(value="Select a CSV file to begin importing.")

    results_card = tk.Frame(frame, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=14, pady=12)
    results_card.grid(row=1, column=0, sticky="nsew")
    results_card.grid_rowconfigure(1, weight=1)
    results_card.grid_columnconfigure(0, weight=1)

    tk.Label(results_card, textvariable=summary_var, bg=BG_CARD, fg=TEXT_DARK, font=(FONT_FAMILY, 10, "bold"), anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 8))

    rej_cols = [
        ("row", "Row #", 80, "center"),
        ("id", "Activity ID", 120, "center"),
        ("reason", "Reason for Rejection", 620, "w"),
    ]
    tree_box, rej_tree = create_activity_treeview(results_card, rej_cols)
    tree_box.grid(row=1, column=0, sticky="nsew")

    def run_import(file_path):
        if not file_path:
            return
        result = import_activities_from_csv(
            file_path,
            state["activities"],
            csv_path=DEFAULT_CSV_PATH,
            json_path=DEFAULT_JSON_PATH,
        )

        for row_id in rej_tree.get_children():
            rej_tree.delete(row_id)

        if not result["success"]:
            summary_var.set(f"Import failed: {result['error']}")
            messagebox.showerror("Import Failed", result["error"])
            return

        for rej in result["rejected_rows"]:
            rej_tree.insert("", "end", values=(rej["row_number"], rej["activity_id"], rej["reason"]))

        imported = result["imported_count"]
        rejected = len(result["rejected_rows"])
        summary_var.set(
            f"Import Complete ({os.path.basename(file_path)}): "
            f"{imported} records imported | {rejected} rows rejected"
        )
        update_header_badge(state)
        set_status(state, f"Imported {imported} records from {os.path.basename(file_path)} ({rejected} rejected).")

        msg = f"Successfully imported {imported} valid record(s).\nRejected rows: {rejected}."
        if result["warnings"]:
            msg += "\n\nWarnings:\n" + "\n".join(result["warnings"][:5])
        messagebox.showinfo("CSV Import Summary", msg)

    def browse_csv():
        selected = filedialog.askopenfilename(
            title="Select Activity CSV File",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        run_import(selected)

    btn_row = tk.Frame(top_card, bg=BG_CARD)
    btn_row.pack(fill="x")
    tk.Button(
        btn_row,
        text="📂 Browse & Import CSV File",
        bg=PRIMARY_BLUE,
        fg="white",
        bd=0,
        padx=14,
        pady=8,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=browse_csv,
    ).pack(side="left", padx=(0, 10))

    tk.Button(
        btn_row,
        text="🧪 Test Import with data/sample_data.csv",
        bg=ACCENT_GREEN,
        fg="white",
        bd=0,
        padx=14,
        pady=8,
        font=(FONT_FAMILY, 9, "bold"),
        cursor="hand2",
        command=lambda: run_import(SAMPLE_CSV_PATH),
    ).pack(side="left")
