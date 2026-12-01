import csv
import json
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "ui_settings.json")
DEFAULT_SETTINGS = {"server": "http://127.0.0.1:5001", "theme": "dark", "page_size": 8}
UI_FONT_FAMILY = "Segoe UI"


def format_name_for_display(record):
    surname = str(record.get("surname") or "").strip()
    first_name = str(record.get("first_name") or "").strip()
    middle_name = str(record.get("middle_name") or "").strip()
    if surname and first_name:
        return " ".join(part for part in (surname, first_name, middle_name) if part)
    return str(record.get("name") or "")

PAGES = ("Dashboard", "Register Card", "Registered Cards", "Recent Taps", "Reports", "Settings")
NAV_ICONS = {
    "Dashboard": "▦",
    "Register Card": "＋",
    "Registered Cards": "▤",
    "Recent Taps": "◷",
    "Reports": "▥",
    "Settings": "⚙",
}
PAGE_META = {
    "Dashboard": ("Dashboard", "Live overview of cards and today's attendance"),
    "Register Card": ("Register Card", "Capture a card UID and register the person"),
    "Registered Cards": ("Registered Cards", "Every card that is registered in the system"),
    "Recent Taps": ("Recent Taps", "Time in / time out records from the reader"),
    "Reports": ("Reports", "Attendance breakdown and CSV exports"),
    "Settings": ("Settings", "Server connection, table size and appearance"),
}

THEMES = {
    "dark": {
        "bg": "#080C12", "sidebar": "#070B10", "panel": "#0D131D", "panel_2": "#111A26",
        "border": "#223142", "ctrl_border": "#2A3A4B",
        "text": "#F4F7FB", "muted": "#8FA3B9", "label": "#C2CEDA",
        "blue": "#68A8E8", "cyan": "#54C9C0", "green": "#22C55E", "green_text": "#22C55E",
        "red": "#F05268", "red_text": "#F05268", "amber": "#E9B96E", "purple": "#B7A2E5",
        "entry": "#0A111B", "hover": "#172333", "sep": "#1A2633",
        "nav_text": "#AFC0D0", "nav_hover": "#121C28", "nav_active": "#1B2A38",
        "nav_active_text": "#FFFFFF", "sidebar_text": "#F4F7FB", "sidebar_muted": "#9DAFC0",
        "sidebar_panel": "#0D1721", "sidebar_border": "#203140", "soft": "#15343A",
        "primary": "#167D86", "primary_hover": "#176F76", "button_primary": "#167D86",
        "primary_text": "#FFFFFF",
        "primary_border": "#167D86", "secondary_hover": "#172333", "secondary_hover_text": "#F4F7FB",
        "disabled_bg": "#202A36", "disabled_border": "#354456", "disabled_text": "#9BAABC",
        "danger_fg": "#2A171D", "danger_hover": "#49222B", "danger_hover_text": "#FFFFFF",
        "danger_border": "#63303B",
        "scroll": "#2A3949", "scroll_hover": "#3B4D60",
        "avatar": "#17232F", "logo_bg": "#102A2C", "accent": "#167D86",
        "accent_hover": "#176F76", "glow": "#176F76", "decoration": "#111A24",
    },
    "light": {
        "bg": "#F5F7FA", "sidebar": "#FFFFFF", "panel": "#FFFFFF", "panel_2": "#F0F3F7",
        "border": "#E0E6ED", "ctrl_border": "#CDD6E0",
        "text": "#243247", "muted": "#5F6F84", "label": "#44556B",
        "blue": "#526B91", "cyan": "#526B91", "green": "#16A05D", "green_text": "#087542",
        "red": "#DC3545", "red_text": "#B42332", "amber": "#946000", "purple": "#745DA8",
        "entry": "#FFFFFF", "hover": "#E8EEF5", "sep": "#E4EAF0",
        "nav_text": "#4A5C73", "nav_hover": "#F0F3F7", "nav_active": "#E8EEF5",
        "nav_active_text": "#243247", "sidebar_text": "#243247", "sidebar_muted": "#5F6F84",
        "sidebar_panel": "#F8FAFC", "sidebar_border": "#E0E6ED", "soft": "#E8EEF5",
        "primary": "#526B91", "primary_hover": "#405879", "button_primary": "#526B91",
        "primary_text": "#FFFFFF",
        "primary_border": "#526B91", "secondary_hover": "#E8EEF5", "secondary_hover_text": "#243247",
        "disabled_bg": "#EAEEF3", "disabled_border": "#D8E0E8", "disabled_text": "#7A8797",
        "danger_fg": "#FDECEF", "danger_hover": "#B42332", "danger_hover_text": "#FFFFFF",
        "danger_border": "#EDB7BE",
        "scroll": "#CBD5E1", "scroll_hover": "#AEBCCA",
        "avatar": "#E8EEF5", "logo_bg": "#E8EEF5", "accent": "#526B91",
        "accent_hover": "#405879", "glow": "#758FB0", "decoration": "#EDF1F6",
    },
    "maroon": {
        "bg": "#FBF6F9", "sidebar": "#50002F", "panel": "#FFFFFF", "panel_2": "#FFFFFF",
        "border": "#EAD8E3", "ctrl_border": "#EAD8E3",
        "text": "#35152B", "muted": "#806779", "label": "#5F4053",
        "blue": "#1B476C", "cyan": "#850044", "green": "#16A05D", "green_text": "#087542",
        "red": "#DC3545", "red_text": "#B42332", "amber": "#946000", "purple": "#745269",
        "entry": "#FFFFFF", "hover": "#F8E6EF", "sep": "#F0E2EA",
        "nav_text": "#F8E6EF", "nav_hover": "#6A1647", "nav_active": "#A12A68",
        "nav_active_text": "#FFFFFF", "sidebar_text": "#FFFFFF",
        "sidebar_muted": "#EAD8E3", "sidebar_panel": "#650E3E",
        "sidebar_border": "#762052", "soft": "#F8E6EF",
        "primary": "#850044", "primary_hover": "#50002F", "button_primary": "#850044",
        "primary_text": "#FFFFFF",
        "primary_border": "#850044", "secondary_hover": "#50002F", "secondary_hover_text": "#FFFFFF",
        "disabled_bg": "#F0E7EC",
        "disabled_border": "#D9C3CF", "disabled_text": "#725665",
        "danger_fg": "#FDECEF", "danger_hover": "#B42332", "danger_hover_text": "#FFFFFF",
        "danger_border": "#E9AAB5",
        "scroll": "#D9B6C8", "scroll_hover": "#C991AF",
        "avatar": "#F8E6EF", "logo_bg": "#F8E6EF", "accent": "#850044",
        "accent_hover": "#50002F", "glow": "#B75A88", "decoration": "#F2E7ED",
    },
    "green": {
        "bg": "#F1F8F4", "sidebar": "#004D35", "panel": "#FFFFFF", "panel_2": "#E9F4ED",
        "border": "#CDE5D6", "ctrl_border": "#C5DDCE",
        "text": "#163C2B", "muted": "#5C7467", "label": "#365D49",
        "blue": "#1B476C", "cyan": "#007F3E", "green": "#16A05D", "green_text": "#087542",
        "red": "#DC3545", "red_text": "#B42332", "amber": "#946000", "purple": "#745269",
        "entry": "#FFFFFF", "hover": "#DDF2E5", "sep": "#D9EDE0",
        "nav_text": "#EAF7EF", "nav_hover": "#006448", "nav_active": "#00A66C",
        "nav_active_text": "#002D1D", "sidebar_text": "#FFFFFF", "sidebar_muted": "#D0E9DA",
        "sidebar_panel": "#003824", "sidebar_border": "#1A7655", "soft": "#DDF2E5",
        "primary": "#008B43", "primary_hover": "#006F36", "button_primary": "#007F3E",
        "primary_text": "#FFFFFF",
        "primary_border": "#007F3E", "secondary_hover": "#DDF2E5", "secondary_hover_text": "#163C2B",
        "disabled_bg": "#E7F0EA", "disabled_border": "#C8D9CE", "disabled_text": "#6F8177",
        "danger_fg": "#FDECEF", "danger_hover": "#B42332", "danger_hover_text": "#FFFFFF",
        "danger_border": "#EDB7BE",
        "scroll": "#C0D9C9", "scroll_hover": "#9CC7AB",
        "avatar": "#DDF2E5", "logo_bg": "#DDF2E5", "accent": "#008B43",
        "accent_hover": "#006F36", "glow": "#00A66C", "decoration": "#E4F1E8",
    },
}


def load_settings():
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as handle:
            settings.update(json.load(handle))
    except (OSError, ValueError):
        pass
    if settings.get("theme") not in THEMES:
        settings["theme"] = "dark"
    return settings


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as handle:
            json.dump(settings, handle, indent=2)
    except OSError:
        pass


# --------------------------------------------------------------------------------------
# Reusable table (used by the "Registered Cards" page and the "Recent Taps" page)
# --------------------------------------------------------------------------------------
class DataTable:
    def __init__(self, app, parent, kind):
        self.app = app
        self.kind = kind  # "users" or "logs"
        self.page = 0
        self.selected = tk.StringVar(value="")
        t = app.t

        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        toolbar = ctk.CTkFrame(parent, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=15, pady=(14, 9))
        toolbar.grid_columnconfigure(0, weight=1)

        title = "Registered Cards" if kind == "users" else "Recent Taps (In/Out)"
        ctk.CTkLabel(toolbar, text=title, text_color=t["text"],
                     font=ctk.CTkFont(family=UI_FONT_FAMILY, size=14, weight="bold"))\
            .grid(row=0, column=0, sticky="w", padx=4)

        self.filter_var = tk.StringVar(value="All")
        values = ["All", "Students", "Visitors"] if kind == "users" else \
                 ["All", "Still in", "Missing time out", "Overstay"]
        app.menu(toolbar, values, self.filter_var, lambda _v: self.on_filter(), width=160)\
            .grid(row=0, column=1, padx=(8, 0))

        self.search = app.entry(toolbar, "Search cards" if kind == "users" else "Search taps",
                                width=220, height=34)
        self.search.grid(row=0, column=2, padx=8)
        self.search.bind("<KeyRelease>", self.on_filter)
        app.btn(toolbar, "Refresh", command=app.refresh_all, width=80, height=34).grid(row=0, column=3)

        self.table = ctk.CTkScrollableFrame(parent, fg_color="transparent",
                                            scrollbar_button_color=t["scroll"],
                                            scrollbar_button_hover_color=t["scroll_hover"])
        self.table.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 5))

        footer = ctk.CTkFrame(parent, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=17, pady=(3, 13))
        footer.grid_columnconfigure(0, weight=1)
        self.result_count = ctk.CTkLabel(
            footer, text="", text_color=t["muted"],
            font=ctk.CTkFont(family=UI_FONT_FAMILY, size=10))
        self.result_count.grid(row=0, column=0, sticky="w")

        self.delete_button = None
        self.edit_button = None
        self.code_button = None
        if kind == "users":
            self.edit_button = app.btn(footer, "Edit student", command=self.edit_selected,
                                       width=112, height=32)
            self.edit_button.grid(row=0, column=1, padx=(0, 8))
            app.set_button_state(self.edit_button, "disabled")
            self.code_button = app.btn(footer, "Activation code", command=self.code_selected,
                                       width=128, height=32)
            self.code_button.grid(row=0, column=2, padx=(0, 8))
            app.set_button_state(self.code_button, "disabled")
            self.delete_button = app.btn(footer, "Delete selected", command=self.delete_selected,
                                         kind="danger", width=132, height=32)
            self.delete_button.grid(row=0, column=3, padx=(0, 12))
            app.set_button_state(self.delete_button, "disabled")
            page_column = 4
        else:
            page_column = 1
        self.previous_button = app.btn(footer, "Previous", command=lambda: self.change_page(-1),
                                       kind="ghost", width=78, height=30)
        self.previous_button.grid(row=0, column=page_column, padx=(16, 3) if kind == "users" else 3)
        self.page_label = ctk.CTkLabel(footer, text="1 / 1", width=55, text_color=t["muted"],
                                       font=ctk.CTkFont(family=UI_FONT_FAMILY, size=10))
        self.page_label.grid(row=0, column=page_column + 1, padx=3)
        self.next_button = app.btn(footer, "Next", command=lambda: self.change_page(1),
                                   kind="ghost", width=60, height=30)
        self.next_button.grid(row=0, column=page_column + 2, padx=3)

    # ---- filtering -------------------------------------------------------------------
    def on_filter(self, _event=None):
        self.page = 0
        self.render()

    def change_page(self, delta):
        self.page += delta
        self.render()

    def rows(self):
        app = self.app
        query = self.search.get().strip().casefold()
        choice = self.filter_var.get()
        if self.kind == "users":
            rows = app.users
            if choice == "Students":
                rows = [r for r in rows if r.get("role") == "student"]
            elif choice == "Visitors":
                rows = [r for r in rows if r.get("role") == "visitor"]
            fields = ("rfid_uid", "student_number", "name", "role", "registered_at")
        else:
            rows = app.logs
            if choice == "Missing time out":
                rows = [r for r in rows if r.get("flag") == "MISSING_TIME_OUT"]
            elif choice == "Overstay":
                rows = [r for r in rows if r.get("flag") == "OVERSTAY"]
            elif choice == "Still in":
                rows = [r for r in rows if not r.get("time_out") and not r.get("flag")]
            fields = ("name", "student_number", "role", "time_in", "time_out", "flag")
        if not query:
            return rows
        return [r for r in rows if query in " ".join(str(r.get(k, "")) for k in fields).casefold()]

    # ---- drawing ---------------------------------------------------------------------
    def render(self):
        app, t = self.app, self.app.t
        for child in self.table.winfo_children():
            child.destroy()

        users_view = self.kind == "users"
        if users_view:
            columns, weights = ["", "UID", "Student No.", "Name", "Role", "Type", "Registered At"], [0, 2, 2, 3, 1, 1, 2]
        else:
            columns, weights = ["Name", "Student No.", "Role", "Time In", "Time Out", "Status"], [3, 2, 1, 2, 2, 2]

        for column, title in enumerate(columns):
            weight = weights[column]
            self.table.grid_columnconfigure(column, weight=weight, minsize=36 if weight == 0 else 70)
            ctk.CTkLabel(self.table, text=title, anchor="w", text_color=t["muted"],
                         font=ctk.CTkFont(family=UI_FONT_FAMILY, size=10, weight="bold"))\
                .grid(row=0, column=column, sticky="ew", padx=9, pady=(8, 11))

        rows = self.rows()
        size = app.page_size()
        total_pages = max(1, (len(rows) + size - 1) // size)
        self.page = min(self.page, total_pages - 1)
        start = self.page * size
        visible = rows[start:start + size]

        if not visible:
            filtered = bool(self.search.get().strip()) or self.filter_var.get() != "All"
            ctk.CTkLabel(self.table, text="No matching records." if filtered else "No records yet.",
                         text_color=t["muted"],
                         font=ctk.CTkFont(family=UI_FONT_FAMILY, size=12))\
                .grid(row=1, column=0, columnspan=len(columns), sticky="ew", pady=45)
        else:
            for index, data in enumerate(visible):
                row = 1 + index * 2
                (self.user_row if users_view else self.log_row)(row, data)

        first = start + 1 if rows else 0
        label = f"Showing {first}-{start + len(visible)} of {len(rows)} records"
        if not users_view:
            label += "  |  Latest 30 attendance records"
        self.result_count.configure(text=label)
        self.page_label.configure(text=f"{self.page + 1} / {total_pages}")
        self.app.set_button_state(
            self.previous_button, "normal" if self.page > 0 else "disabled")
        self.app.set_button_state(
            self.next_button, "normal" if self.page + 1 < total_pages else "disabled")
        if self.delete_button is not None:
            self.update_delete_button()

    def separator(self, row, columns):
        ctk.CTkFrame(self.table, height=1, fg_color=self.app.t["sep"], corner_radius=0)\
            .grid(row=row, column=0, columnspan=columns, sticky="ew", padx=8, pady=(0, 1))

    def user_row(self, row, user):
        app, t = self.app, self.app.t
        uid = user["rfid_uid"]
        ctk.CTkRadioButton(self.table, text="", variable=self.selected, value=uid, width=20,
                           fg_color=t["accent"], hover_color=t["accent_hover"],
                           command=self.update_delete_button)\
            .grid(row=row, column=0, sticky="w", padx=(8, 0), pady=8)
        if user.get("is_expired"):
            card_type = "Expired"
        elif user["is_temp"]:
            card_type = "Temporary"
        else:
            card_type = "Permanent"
        values = (uid, user.get("student_number") or "", format_name_for_display(user), user["role"].title(),
                  card_type, user["registered_at"])
        for column, value in enumerate(values, start=1):
            color = t["cyan"] if column == 1 else t["text"]
            if column == 4:
                color = t["blue"] if value.lower() == "student" else t["purple"]
            elif column in (2, 6):
                color = t["muted"]
            ctk.CTkLabel(self.table, text=str(value), anchor="w", text_color=color,
                         font=ctk.CTkFont(family=UI_FONT_FAMILY, size=10))\
                .grid(row=row, column=column, sticky="ew", padx=9, pady=8)
        self.separator(row + 1, 7)

    def log_row(self, row, log):
        t = self.app.t
        flag = log.get("flag")
        flag_text = {"MISSING_TIME_OUT": "Missing time out", "OVERSTAY": "Overstay"}.get(flag, "")
        time_out = log["time_out"] or ("Not timed out" if flag == "MISSING_TIME_OUT" else "Still in")
        values = (format_name_for_display(log), log.get("student_number") or "", log["role"].title(),
                  log["time_in"] or "--", time_out, flag_text or "OK")
        for column, value in enumerate(values):
            color = t["text"]
            if column == 2:
                color = t["blue"] if value.lower() == "student" else t["purple"]
            elif column == 1:
                color = t["muted"]
            elif column == 4:
                color = t["green"] if value == "Still in" else (t["amber"] if value == "Not timed out" else t["text"])
            elif column == 5:
                color = t["amber"] if flag == "MISSING_TIME_OUT" else (t["red"] if flag == "OVERSTAY" else t["muted"])
            color = self.app.status_text_color(color)
            ctk.CTkLabel(self.table, text=str(value), anchor="w", text_color=color,
                         font=ctk.CTkFont(family=UI_FONT_FAMILY, size=10))\
                .grid(row=row, column=column, sticky="ew", padx=9, pady=10)
        self.separator(row + 1, 6)

    def update_delete_button(self):
        if self.delete_button is not None:
            self.app.set_button_state(
                self.delete_button, "normal" if self.selected.get() else "disabled")
        if self.edit_button is not None:
            selected = next((user for user in self.app.users
                             if user["rfid_uid"] == self.selected.get()), None)
            is_student = "normal" if selected and selected.get("role") == "student" else "disabled"
            self.app.set_button_state(self.edit_button, is_student)
            if self.code_button is not None:
                self.app.set_button_state(self.code_button, is_student)

    def code_selected(self):
        uid = self.selected.get()
        user = next((item for item in self.app.users if item["rfid_uid"] == uid), None)
        if user and user.get("role") == "student":
            self.app.issue_activation_code(user)

    def edit_selected(self):
        uid = self.selected.get()
        user = next((item for item in self.app.users if item["rfid_uid"] == uid), None)
        if user and user.get("role") == "student":
            self.app.edit_student(user)

    def delete_selected(self):
        uid = self.selected.get()
        if self.app.delete_card(uid):
            self.selected.set("")


# --------------------------------------------------------------------------------------
# Main application
# --------------------------------------------------------------------------------------
class RfidApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        self.theme_mode = self.settings["theme"]
        self.apply_theme()

        self.title("RFID Attendance | Admin")
        self.geometry("1360x850")
        self.minsize(900, 640)
        self.configure(fg_color=self.t["bg"])

        self.users = []
        self.logs = []
        self.today_count = 0
        self.role_var = tk.StringVar(value="student")
        self.active_nav = "Dashboard"
        self.capture_count = None
        self.capture_animation_token = 0
        self.last_seen_tap_count = None
        self.last_status_check = 0
        self.nav_buttons = {}
        self.pages = {}
        self.tables = {}
        self._button_styles = {}
        self.compact_layout = None
        self.bind("<Configure>", self._on_window_configure, add="+")

        self.build_layout()
        self.refresh_all()
        self.poll_capture()

    # ---- theme -----------------------------------------------------------------------
    @property
    def glass(self):
        return self.theme_mode != "dark"

    def apply_theme(self):
        self.t = THEMES[self.theme_mode]
        ctk.set_appearance_mode("dark" if self.theme_mode == "dark" else "light")

    def status_text_color(self, color):
        if color == self.t["green"]:
            return self.t.get("green_text", color)
        if color == self.t["red"]:
            return self.t.get("red_text", color)
        return color

    def toggle_theme(self):
        self.set_theme("light" if self.theme_mode == "dark" else "dark")

    def set_theme(self, mode):
        mode = mode.lower()
        if mode == self.theme_mode:
            return
        if hasattr(self, "capture_animation_token"):
            self.stop_capture_animation()
        keep = {}
        if hasattr(self, "uid_entry"):
            keep = {
                "uid": self.uid_entry.get(),
                "surname": self.surname_entry.get(),
                "first_name": self.first_name_entry.get(),
                "middle_name": self.middle_name_entry.get(),
                "student_number": self.student_number_entry.get(),
                "role": self.role_var.get(),
                "time_limit": self.time_limit_input.get(),
            }
        self.theme_mode = mode
        self.settings["theme"] = mode
        save_settings(self.settings)
        self.apply_theme()
        self.configure(fg_color=self.t["bg"])
        for child in self.winfo_children():
            child.destroy()
        self.nav_buttons, self.pages, self.tables = {}, {}, {}
        self._button_styles.clear()
        self.compact_layout = None
        self.build_layout()
        if keep:
            self.uid_entry.insert(0, keep["uid"])
            self.surname_entry.insert(0, keep["surname"])
            self.first_name_entry.insert(0, keep["first_name"])
            self.middle_name_entry.insert(0, keep["middle_name"])
            self.student_number_entry.insert(0, keep["student_number"])
            self.role_var.set(keep["role"])
            self.time_limit_input.insert(0, keep["time_limit"])
        self.refresh_all()

    def page_size(self):
        try:
            return max(1, int(self.settings.get("page_size", 8)))
        except (TypeError, ValueError):
            return 8

    # ---- styled widget factories -------------------------------------------------------
    def descendants(self, widget):
        found = []
        for child in widget.winfo_children():
            found.append(child)
            found.extend(self.descendants(child))
        return found

    def glow_border(self, widget, rest=None, tree=False):
        """Add a subtle theme-colored border while the pointer is over the widget."""
        if not self.glass:
            return widget
        t = self.t
        rest = rest or (lambda: (t["ctrl_border"], 1))

        def inside(event):
            try:
                hit = widget.winfo_containing(event.x_root, event.y_root)
            except Exception:
                return False
            while hit is not None:
                if hit is widget:
                    return True
                hit = getattr(hit, "master", None)
            return False

        def enter(_event=None):
            try:
                widget.configure(border_color=t["glow"], border_width=2)
            except Exception:
                pass

        def leave(event=None):
            if tree and event is not None and inside(event):
                return
            if getattr(widget, "_glow_hold", False):
                return
            try:
                color, width = rest()
                widget.configure(border_color=color, border_width=width)
            except Exception:
                pass

        targets = [widget] + (self.descendants(widget) if tree else [])
        for target in targets:
            try:
                target.bind("<Enter>", enter, add="+")
                target.bind("<Leave>", leave, add="+")
            except Exception:
                pass
        return widget

    def card(self, parent, radius=16):
        t = self.t
        frame = ctk.CTkFrame(parent, fg_color=t["panel"], corner_radius=radius,
                             border_width=1, border_color=t["border"])
        return frame

    def finish_card(self, frame):
        """Call after a card is fully built so hover glow can be attached to it."""
        t = self.t
        if self.glass:
            self.glow_border(frame, rest=lambda: (t["border"], 1), tree=True)
        return frame

    def btn(self, parent, text, command=None, kind="default", width=None, height=36, **extra):
        t = self.t
        styles = {
            "default": (t["panel_2"], t["secondary_hover"], t["text"], t["ctrl_border"], 1),
            "primary": (
                t["button_primary"], t["primary_hover"], t["primary_text"], t["primary_border"], 1),
            "danger": (t["danger_fg"], t["danger_hover"],
                       self.status_text_color(t["red"]), t["danger_border"], 1),
            "ghost": ("transparent", t["secondary_hover"], t["text"], t["ctrl_border"], 0),
        }
        fg, hover, color, border, border_width = styles[kind]
        options = dict(text=text, command=command, height=height, corner_radius=10, fg_color=fg,
                       hover_color=hover, border_width=border_width, border_color=border,
                       text_color=color, text_color_disabled=t.get("disabled_text", t["muted"]),
                       font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11, weight="bold"))
        if width:
            options["width"] = width
        options.update(extra)
        button = ctk.CTkButton(parent, **options)
        self._button_styles[button] = {
            key: options[key]
            for key in ("fg_color", "hover_color", "text_color", "border_color", "border_width")
        }
        self.glow_border(button, rest=lambda: (border, border_width))

        if kind in ("default", "ghost", "danger"):
            hover_text = t["danger_hover_text"] if kind == "danger" else t["secondary_hover_text"]

            def hover_in(_event=None):
                if button.cget("state") == "normal":
                    button.configure(text_color=hover_text)

            def hover_out(_event=None):
                if button.cget("state") == "normal":
                    button.configure(text_color=color)

            button.bind("<Enter>", hover_in, add="+")
            button.bind("<Leave>", hover_out, add="+")

        def focus_in(_event=None):
            button.configure(border_color=t["glow"], border_width=2)

        def focus_out(_event=None):
            button.configure(border_color=border, border_width=border_width)

        button.bind("<FocusIn>", focus_in, add="+")
        button.bind("<FocusOut>", focus_out, add="+")
        return button

    def set_button_state(self, button, state, **options):
        if state == "disabled":
            style = {
                "fg_color": self.t["disabled_bg"],
                "hover_color": self.t["disabled_bg"],
                "text_color": self.t["disabled_text"],
                "border_color": self.t["disabled_border"],
            }
        else:
            style = dict(self._button_styles[button])
        style.update(options)
        options = style
        button.configure(state=state, **options)

    def entry(self, parent, placeholder="", width=None, height=38):
        t = self.t
        options = dict(height=height, fg_color=t["entry"], border_color=t["ctrl_border"],
                       text_color=t["text"], placeholder_text=placeholder,
                       placeholder_text_color=t["muted"], corner_radius=10,
                       font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11))
        if width:
            options["width"] = width
        field = ctk.CTkEntry(parent, **options)
        self.glow_border(field)
        if self.glass:
            def focus_in(_e=None):
                field._glow_hold = True
                field.configure(border_color=t["glow"], border_width=2)

            def focus_out(_e=None):
                field._glow_hold = False
                field.configure(border_color=t["ctrl_border"], border_width=1)

            field.bind("<FocusIn>", focus_in, add="+")
            field.bind("<FocusOut>", focus_out, add="+")
        return field

    def menu(self, parent, values, variable=None, command=None, width=150):
        t = self.t
        options = list(values)
        selected = variable or tk.StringVar(master=parent, value=options[0] if options else "")
        search = tk.StringVar(master=parent, value=selected.get())

        def select_item(value):
            if value not in options:
                return
            selected.set(value)
            search.set(value)
            widget.configure(values=options)
            if command:
                command(value)

        widget = ctk.CTkComboBox(
            parent, values=options, variable=search, command=select_item,
            width=width, height=34, corner_radius=8, border_width=1,
            fg_color=t["panel_2"], border_color=t["ctrl_border"],
            button_color=t["panel_2"], button_hover_color=t["hover"],
            text_color=t["text"], dropdown_fg_color=t["panel"],
            dropdown_text_color=t["text"], dropdown_hover_color=t["hover"],
            font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11),
            dropdown_font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11),
            justify="left",
        )

        def filter_items(_event=None):
            query = widget.get().strip().casefold()
            matches = [item for item in options if query in item.casefold()]
            widget.configure(values=matches or ["No items found"])

        def finish_search(_event=None):
            def restore_or_select():
                query = search.get().strip().casefold()
                match = next((item for item in options if item.casefold() == query), None)
                if match:
                    select_item(match)
                else:
                    search.set(selected.get())
                    widget.configure(values=options)
                widget.configure(border_color=t["ctrl_border"])

            widget.after(100, restore_or_select)

        widget._entry.bind(
            "<FocusIn>", lambda _event: widget.configure(border_color=t["glow"]), add="+")
        widget._entry.bind("<KeyRelease>", filter_items, add="+")
        widget._entry.bind("<FocusOut>", finish_search, add="+")
        if self.glass:
            def enter(_e=None):
                widget.configure(fg_color=t["hover"], button_color=t["glow"])

            def leave(_e=None):
                widget.configure(fg_color=t["panel_2"], button_color=t["panel_2"])

            try:
                widget.bind("<Enter>", enter, add="+")
                widget.bind("<Leave>", leave, add="+")
            except Exception:
                pass
        return widget

    def label(self, parent, text, size=11, bold=False, color=None, **kw):
        return ctk.CTkLabel(parent, text=text, text_color=color or self.t["text"],
                            font=ctk.CTkFont(family=UI_FONT_FAMILY, size=size,
                                             weight="bold" if bold else "normal"), **kw)

    def card_title(self, parent, title, subtitle=None):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        self.label(box, title, 15, True).pack(anchor="w")
        if subtitle:
            self.label(box, subtitle, 10, color=self.t["muted"]).pack(anchor="w", pady=(3, 0))
        return box

    def settings_section_header(self, parent, icon, title, subtitle):
        t = self.t
        header = ctk.CTkFrame(parent, fg_color="transparent")
        icon_badge = ctk.CTkFrame(
            header, width=58, height=58, corner_radius=29,
            fg_color=t.get("soft", t["panel_2"]))
        icon_badge.pack(side="left", padx=(0, 16))
        icon_badge.pack_propagate(False)
        ctk.CTkLabel(
            icon_badge, text=icon, text_color=t["cyan"],
            font=ctk.CTkFont(family="Segoe UI Symbol", size=22, weight="bold"))\
            .pack(expand=True)
        self.card_title(header, title, subtitle).pack(side="left", anchor="center")
        return header

    def add_theme_decorations(self, page):
        if self.theme_mode not in ("maroon", "green"):
            return
        canvas = tk.Canvas(page, bg=self.t["bg"], highlightthickness=0, bd=0, takefocus=0)
        canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

        def draw(event):
            width = max(event.width, 1)
            height = max(event.height, 1)
            canvas.delete("theme-decoration")
            canvas.create_arc(
                -width * 0.26, -height * 0.55, width * 0.42, height * 0.30,
                start=220, extent=155, style="arc", outline=self.t["decoration"],
                width=3, tags="theme-decoration")
            canvas.create_arc(
                width * 0.68, height * 0.70, width * 1.26, height * 1.42,
                start=35, extent=165, style="arc", outline=self.t["decoration"],
                width=3, tags="theme-decoration")

        canvas.bind("<Configure>", draw, add="+")

    # ---- layout ------------------------------------------------------------------------
    def build_layout(self):
        t = self.t
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.build_sidebar()

        content = ctk.CTkFrame(self, fg_color=t["bg"], corner_radius=0)
        self.content = content
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)
        self.build_header(content)

        host = ctk.CTkFrame(content, fg_color="transparent")
        self.page_host = host
        host.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 22))
        host.grid_columnconfigure(0, weight=1)
        host.grid_rowconfigure(0, weight=1)

        builders = {
            "Dashboard": self.build_dashboard_page,
            "Register Card": self.build_register_page,
            "Registered Cards": self.build_cards_page,
            "Recent Taps": self.build_taps_page,
            "Reports": self.build_reports_page,
            "Settings": self.build_settings_page,
        }
        for name, builder in builders.items():
            frame = ctk.CTkFrame(host, fg_color="transparent")
            frame.grid(row=0, column=0, sticky="nsew")
            frame.grid_columnconfigure(0, weight=1)
            self.add_theme_decorations(frame)
            builder(frame)
            self.pages[name] = frame
        self.show_page(self.active_nav)
        self.apply_responsive_layout(self.winfo_width())

    def _on_window_configure(self, event):
        if event.widget is self:
            self.apply_responsive_layout(event.width)

    def apply_responsive_layout(self, width):
        if width <= 1:
            width = int(self.geometry().split("x", 1)[0])
        scale = ctk.ScalingTracker.get_widget_scaling(self)
        compact = width / scale < 1120
        if compact == self.compact_layout:
            return
        self.compact_layout = compact
        self.sidebar.configure(width=190 if compact else 218)
        self.page_host.grid_configure(
            padx=18 if compact else 30,
            pady=(0, 16 if compact else 22))
        self.header.grid_configure(
            padx=18 if compact else 30,
            pady=(20, 12) if compact else (24, 14))
        if compact:
            self.header.grid_columnconfigure(0, weight=1)
            self.header.grid_columnconfigure(1, weight=0)
            self.header.grid_columnconfigure(2, weight=0)
            self.header_titles.grid_configure(row=0, column=0, sticky="w")
            self.admin_profile.grid_configure(row=0, column=1, sticky="e", padx=0)
            self.status_group.grid_configure(
                row=1, column=0, columnspan=2, sticky="w", padx=0, pady=(8, 0))
        else:
            self.header.grid_columnconfigure(0, weight=1)
            self.header.grid_columnconfigure(1, weight=0)
            self.header.grid_columnconfigure(2, weight=0)
            self.header_titles.grid_configure(row=0, column=0, sticky="w")
            self.status_group.grid_configure(
                row=0, column=1, sticky="e", padx=(12, 12), pady=0)
            self.admin_profile.grid_configure(row=0, column=2, sticky="e")

    def show_page(self, name):
        for key, frame in self.pages.items():
            if key == name:
                frame.grid()
            else:
                frame.grid_remove()
        title, subtitle = PAGE_META[name]
        self.page_title.configure(text=title)
        self.page_subtitle.configure(text=subtitle)

    def build_sidebar(self):
        t = self.t
        sidebar = ctk.CTkFrame(self, width=218, fg_color=t["sidebar"], corner_radius=0,
                               border_width=0 if self.theme_mode in ("maroon", "green") else 1,
                               border_color=t["sidebar"])
        self.sidebar = sidebar
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        identity = ctk.CTkFrame(sidebar, fg_color="transparent")
        identity.pack(fill="x", padx=21, pady=(27, 32))
        ctk.CTkLabel(identity, text="R", width=38, height=38, corner_radius=12, fg_color=t["logo_bg"],
                     text_color=t["cyan"],
                     font=ctk.CTkFont(family=UI_FONT_FAMILY, size=19, weight="bold")).pack(side="left")
        ctk.CTkLabel(identity, text="RFID\nATTENDANCE", justify="left",
                     text_color=t.get("sidebar_text", t["text"]),
                     font=ctk.CTkFont(family=UI_FONT_FAMILY, size=12, weight="bold"))\
            .pack(side="left", padx=11)

        for label in PAGES:
            button = ctk.CTkButton(
                sidebar, text=f"{NAV_ICONS[label]}   {label}", anchor="w", height=44, corner_radius=10,
                fg_color="transparent", hover_color=t["nav_hover"], text_color=t["nav_text"],
                border_width=0, border_color=t["glow"],
                font=ctk.CTkFont(family=UI_FONT_FAMILY, size=12),
                command=lambda item=label: self.navigate(item))
            button.pack(fill="x", padx=13, pady=3)
            self.nav_buttons[label] = button
            self.glow_border(button, rest=lambda item=label: self.nav_rest(item))
        self.style_nav()

        ctk.CTkFrame(sidebar, fg_color="transparent").pack(fill="both", expand=True)
        help_panel = self.card(sidebar, radius=11)
        help_panel.configure(
            fg_color=t.get("sidebar_panel", t["panel"]),
            border_color=t.get("sidebar_border", t["border"]))
        help_panel.pack(fill="x", padx=14, pady=(8, 17))
        help_heading = ctk.CTkFrame(help_panel, fg_color="transparent")
        help_heading.pack(fill="x", padx=13, pady=(12, 3))
        ctk.CTkLabel(
            help_heading, text="?", width=22, height=22, corner_radius=11,
            fg_color=t.get("soft", t["avatar"]),
            text_color=t["text"], font=ctk.CTkFont(family=UI_FONT_FAMILY, size=12, weight="bold"))\
            .pack(side="left", padx=(0, 7))
        self.label(help_heading, "Need help?", 12, True,
                   color=t.get("sidebar_text", t["text"])).pack(side="left")
        self.label(help_panel, "See PROJECT_GUIDE.md for setup.", 10,
                   color=t.get("sidebar_muted", t["muted"]),
                   wraplength=165, justify="left").pack(anchor="w", padx=13, pady=(0, 12))
        self.finish_card(help_panel)

    def nav_rest(self, item):
        if item == self.active_nav:
            return (self.t["glow"] if self.glass else self.t["sidebar"], 1 if self.glass else 0)
        return (self.t["sidebar"], 0)

    def style_nav(self):
        t = self.t
        for label, button in self.nav_buttons.items():
            selected = label == self.active_nav
            color, width = self.nav_rest(label)
            button.configure(fg_color=t["nav_active"] if selected else "transparent",
                             text_color=t.get("nav_active_text", t["text"]) if selected else t["nav_text"],
                             border_color=color, border_width=width)

    def build_header(self, parent):
        t = self.t
        header = ctk.CTkFrame(parent, fg_color="transparent")
        self.header = header
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        titles = ctk.CTkFrame(header, fg_color="transparent")
        self.header_titles = titles
        titles.grid(row=0, column=0, sticky="w")
        self.page_title = self.label(titles, "RFID Attendance", 25, True)
        self.page_title.pack(anchor="w")
        self.page_subtitle = self.label(titles, "", 11, color=t["muted"])
        self.page_subtitle.pack(anchor="w", pady=(3, 0))

        status_group = ctk.CTkFrame(header, fg_color="transparent")
        self.status_group = status_group
        status_group.grid(row=0, column=1, sticky="e", padx=(12, 12))
        self.server_status_dot = self.label(status_group, "●", 11, color=t["amber"])
        self.server_status_dot.pack(side="left", padx=(0, 5))
        self.server_status_text = self.label(status_group, "Checking server", 10, True, t["muted"])
        self.server_status_text.pack(side="left", padx=(0, 15))
        self.reader_status_dot = self.label(status_group, "●", 11, color=t["amber"])
        self.reader_status_dot.pack(side="left", padx=(0, 5))
        self.reader_status_text = self.label(status_group, "Reader not verified", 10, True, t["amber"])
        self.reader_status_text.pack(side="left")

        profile = self.card(header, radius=9)
        self.admin_profile = profile
        profile.configure(fg_color=t["panel_2"], border_color=t["ctrl_border"])
        profile.grid(row=0, column=2, sticky="e")
        ctk.CTkLabel(profile, text="A", width=28, height=28, corner_radius=14, fg_color=t["avatar"],
                     text_color=t["text"],
                     font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11, weight="bold"))\
            .pack(side="left", padx=(7, 8), pady=6)
        self.label(profile, "Admin", 10, True).pack(side="left", padx=(0, 8))
        toggle = self.btn(profile, "☀" if self.theme_mode == "dark" else "☾",
                          command=lambda: self.after(20, self.toggle_theme),
                          kind="ghost", width=34, height=28)
        toggle.pack(side="left", padx=(0, 8), pady=6)

    # ---- Dashboard page ----------------------------------------------------------------
    def build_dashboard_page(self, page):
        t = self.t
        page.grid_rowconfigure(1, weight=1)

        self.summary_cards = {}
        summary = ctk.CTkFrame(page, fg_color="transparent")
        summary.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        for idx in range(4):
            summary.grid_columnconfigure(idx, weight=1)
        for index, (label, color, footer) in enumerate([
            ("Total Cards", t["blue"], "Registered"), ("Students", t["green"], "Active"),
            ("Visitors", t["amber"], "Temp"), ("Today", t["cyan"], "Visits"),
        ]):
            card = self.card(summary)
            card.grid(row=0, column=index, sticky="nsew", padx=(0, 12) if index < 3 else 0)
            self.label(card, label, 10, True, t["muted"]).pack(anchor="w", padx=16, pady=(14, 0))
            value = self.label(card, "0", 28, True)
            value.pack(anchor="w", padx=16, pady=(6, 0))
            self.label(card, footer, 10, color=self.status_text_color(color))\
                .pack(anchor="w", padx=16, pady=(0, 14))
            self.summary_cards[label] = value
            self.finish_card(card)

        body = ctk.CTkFrame(page, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        activity = self.card(body)
        activity.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        head = ctk.CTkFrame(activity, fg_color="transparent")
        head.pack(fill="x", padx=21, pady=(18, 8))
        self.card_title(head, "Latest activity", "The most recent taps on the reader").pack(side="left")
        self.btn(head, "View all", command=lambda: self.navigate("Recent Taps"),
                 width=84, height=32).pack(side="right")
        self.activity_box = ctk.CTkFrame(activity, fg_color="transparent")
        self.activity_box.pack(fill="both", expand=True, padx=21, pady=(0, 16))
        self.finish_card(activity)

        side = ctk.CTkFrame(body, fg_color="transparent")
        side.grid(row=0, column=1, sticky="nsew")
        side.grid_columnconfigure(0, weight=1)

        quick = self.card(side)
        quick.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.card_title(quick, "Quick actions").pack(anchor="w", padx=21, pady=(18, 10))
        for text, target, kind in (("Register a new card", "Register Card", "primary"),
                                   ("Browse registered cards", "Registered Cards", "default"),
                                   ("Open attendance report", "Reports", "default")):
            self.btn(quick, text, command=lambda dest=target: self.navigate(dest), kind=kind,
                     height=38).pack(fill="x", padx=21, pady=(0, 8))
        ctk.CTkFrame(quick, height=6, fg_color="transparent").pack()
        self.finish_card(quick)

        flags = self.card(side)
        flags.grid(row=1, column=0, sticky="ew")
        self.card_title(flags, "Attendance flags", "Based on the latest records").pack(anchor="w", padx=21, pady=(18, 8))
        self.flag_labels = {}
        for name, color in (("Still in", t["green"]), ("Missing time out", t["amber"]), ("Overstay", t["red"])):
            row = ctk.CTkFrame(flags, fg_color="transparent")
            row.pack(fill="x", padx=21, pady=4)
            self.label(row, name, 11, color=t["label"]).pack(side="left")
            value = self.label(row, "0", 14, True, self.status_text_color(color))
            value.pack(side="right")
            self.flag_labels[name] = value
        ctk.CTkFrame(flags, height=10, fg_color="transparent").pack()
        self.finish_card(flags)

    def fill_activity(self):
        if not hasattr(self, "activity_box"):
            return
        t = self.t
        for child in self.activity_box.winfo_children():
            child.destroy()
        recent = self.logs[:7]
        if not recent:
            self.label(self.activity_box, "No taps yet. Tap a card on the reader.", 12,
                       color=t["muted"]).pack(pady=50)
            return
        for col, weight in enumerate((3, 1, 2, 2)):
            self.activity_box.grid_columnconfigure(col, weight=weight)
        for row, log in enumerate(recent):
            flag = log.get("flag")
            status = {"MISSING_TIME_OUT": "Missing time out", "OVERSTAY": "Overstay"}.get(flag)
            if not status:
                status = "Completed" if log.get("time_out") else "Still in"
            color = t["amber"] if flag == "MISSING_TIME_OUT" else (
                t["red"] if flag == "OVERSTAY" else (t["muted"] if log.get("time_out") else t["green"]))
            color = self.status_text_color(color)
            role = log["role"].title()
            role_color = t["blue"] if role.lower() == "student" else t["purple"]
            for col, (text, tint, bold) in enumerate(((format_name_for_display(log), t["text"], True),
                                                      (role, role_color, False),
                                                      (log["time_in"] or "--", t["muted"], False),
                                                      (status, color, True))):
                self.label(self.activity_box, text, 10, bold, tint, anchor="w")\
                    .grid(row=row * 2, column=col, sticky="ew", padx=6, pady=9)
            ctk.CTkFrame(self.activity_box, height=1, fg_color=t["sep"], corner_radius=0)\
                .grid(row=row * 2 + 1, column=0, columnspan=4, sticky="ew")

    def update_dashboard(self):
        if not hasattr(self, "summary_cards"):
            return
        students = sum(1 for u in self.users if u.get("role") == "student")
        visitors = sum(1 for u in self.users if u.get("role") == "visitor")
        stats = {"Total Cards": len(self.users), "Students": students,
                 "Visitors": visitors, "Today": self.today_count}
        for label, widget in self.summary_cards.items():
            widget.configure(text=str(stats.get(label, 0)))
        counts = self.report_counts()
        self.flag_labels["Still in"].configure(text=str(counts["still_in"]))
        self.flag_labels["Missing time out"].configure(text=str(counts["missing"]))
        self.flag_labels["Overstay"].configure(text=str(counts["overstay"]))
        self.fill_activity()

    # ---- Register Card page ------------------------------------------------------------
    def build_register_page(self, page):
        t = self.t
        page.grid_rowconfigure(1, weight=1)

        panel = self.card(page)
        panel.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        panel.grid_columnconfigure(0, weight=1)
        self.card_title(panel, "Register a New Card",
                        "Press Capture UID, tap the card on the reader, then enter the person's details.")\
            .grid(row=0, column=0, sticky="w", padx=21, pady=(18, 12))
        ctk.CTkFrame(panel, height=1, fg_color=t["sep"], corner_radius=0)\
            .grid(row=1, column=0, sticky="ew", padx=21)

        fields = ctk.CTkFrame(panel, fg_color="transparent")
        fields.grid(row=2, column=0, sticky="ew", padx=21, pady=(14, 17))
        fields.grid_columnconfigure(1, weight=1)
        fields.grid_columnconfigure(3, weight=1)

        self.field_label(fields, "Card UID").grid(row=0, column=0, sticky="w", padx=(0, 12))
        self.uid_entry = self.entry(fields, "Scan or enter card UID", height=39)
        self.uid_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.capture_button = self.btn(fields, "Capture UID", command=self.start_capture, height=39)
        self.capture_button.grid(row=0, column=2, padx=(0, 20))

        self.field_label(fields, "Type").grid(row=0, column=3, sticky="w", padx=(4, 9))
        choices = ctk.CTkFrame(fields, fg_color="transparent")
        choices.grid(row=0, column=4, sticky="w")
        for text, value in (("Student", "student"), ("Visitor", "visitor")):
            ctk.CTkRadioButton(choices, text=text, variable=self.role_var, value=value,
                               fg_color=t["accent"], hover_color=t["accent_hover"],
                               text_color=t["text"],
                               font=ctk.CTkFont(family=UI_FONT_FAMILY, size=11))\
                .pack(side="left", padx=(0, 18))

        self.role_var.trace_add("write", lambda *_args: self._on_role_change())

        # Name fields: label above each entry, capped at NAME_FIELD_MAX px wide so they
        # never stretch across a wide window; they reflow to fewer columns when narrow.
        self.student_name_frame = ctk.CTkFrame(fields, fg_color="transparent")
        self.student_name_frame.grid(row=1, column=0, columnspan=5, sticky="ew", pady=(12, 0))
        self._name_cells = []
        self._name_layout = None
        for label, placeholder in (("Surname", "Required"), ("First Name", "Required"),
                                   ("Middle Name", "Optional")):
            cell = ctk.CTkFrame(self.student_name_frame, fg_color="transparent")
            self.field_label(cell, label).pack(anchor="w", pady=(0, 4))
            field = self.entry(cell, placeholder, height=39, width=self.NAME_FIELD_MAX)
            field.pack(anchor="w")
            self._name_cells.append((cell, field))
        (_, self.surname_entry), (_, self.first_name_entry), (_, self.middle_name_entry) = self._name_cells
        self.student_name_frame.bind("<Configure>", self._reflow_name_fields, add="+")
        self._reflow_name_fields()
        number_row = ctk.CTkFrame(fields, fg_color="transparent")
        number_row.grid(row=2, column=0, columnspan=5, sticky="w", pady=(10, 0))
        self.student_number_label = self.field_label(number_row, "Student Number (required)")
        self.student_number_label.pack(side="left", padx=(0, 10))
        self.student_number_entry = self.entry(number_row, "Enter student number", height=36, width=220)
        self.student_number_entry.pack(side="left")

        self.time_limit_frame = ctk.CTkFrame(fields, fg_color="transparent")
        self.time_limit_frame.grid(row=3, column=0, columnspan=5, sticky="w", pady=(10, 0))
        self.field_label(self.time_limit_frame, "Time Limit").pack(side="left", padx=(0, 8))
        self.time_limit_input = self.entry(self.time_limit_frame, "e.g. 30, 60, 120", height=36, width=110)
        self.time_limit_input.pack(side="left", padx=(0, 6))
        self.time_limit_unit = self.menu(self.time_limit_frame, ["minutes", "hours"],
                                         tk.StringVar(value="minutes"),
                                         command=lambda _v: None, width=84)
        self.time_limit_unit.pack(side="left")
        self.time_limit_frame.grid_remove()
        self._on_role_change()

        actions = ctk.CTkFrame(panel, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", padx=21, pady=(0, 16))
        self.capture_status = self.label(actions, "", 10, color=t["muted"])
        self.capture_status.pack(side="left")
        self.btn(actions, "Save Card", command=self.save_user, kind="primary", width=128,
                 height=38).pack(side="right")
        self.btn(actions, "Clear", command=self.clear_form, width=80, height=38).pack(side="right", padx=(0, 10))
        self.finish_card(panel)

        recent = self.card(page)
        recent.grid(row=1, column=0, sticky="nsew")
        self.card_title(recent, "Recently registered", "The newest cards in the system")\
            .pack(anchor="w", padx=21, pady=(18, 8))
        self.recent_reg_box = ctk.CTkFrame(recent, fg_color="transparent")
        self.recent_reg_box.pack(fill="both", expand=True, padx=21, pady=(0, 16))
        self.finish_card(recent)

    NAME_FIELD_MAX = 260   # widest a name entry may get (unscaled px)
    NAME_FIELD_MIN = 160   # below this, drop to fewer columns
    NAME_FIELD_GAP = 16

    def _reflow_name_fields(self, event=None):
        frame = self.student_name_frame
        scale = ctk.ScalingTracker.get_widget_scaling(frame)
        available = (event.width if event else frame.winfo_width()) / scale
        if available <= 1:  # not laid out yet: use the full-size three-column layout
            available = 3 * self.NAME_FIELD_MAX + 2 * self.NAME_FIELD_GAP
        cols = 3
        while cols > 1 and (available - (cols - 1) * self.NAME_FIELD_GAP) / cols < self.NAME_FIELD_MIN:
            cols -= 1
        width = int(min(self.NAME_FIELD_MAX, (available - (cols - 1) * self.NAME_FIELD_GAP) / cols))
        width = max(width, 100)
        if self._name_layout == (cols, width):
            return
        self._name_layout = (cols, width)
        for index, (cell, field) in enumerate(self._name_cells):
            row, col = divmod(index, cols)
            cell.grid(row=row, column=col, sticky="w",
                      padx=(0, self.NAME_FIELD_GAP if col < cols - 1 else 0),
                      pady=(0 if row == 0 else 9, 0))
            field.configure(width=width)

    def field_label(self, parent, text):
        return self.label(parent, text, 10, True, self.t["label"])

    def clear_form(self):
        if self.capture_count is not None:
            data = self.api("POST", "/capture/cancel")
            if data is None or not data.get("success"):
                messagebox.showwarning(
                    "Capture still active",
                    "The server could not confirm that card capture was cancelled.",
                    parent=self,
                )
                return
            self.capture_count = None
        self.stop_capture_animation()
        self.uid_entry.delete(0, "end")
        self.first_name_entry.delete(0, "end")
        self.surname_entry.delete(0, "end")
        self.middle_name_entry.delete(0, "end")
        self.student_number_entry.delete(0, "end")
        self.role_var.set("student")
        self.capture_status.configure(text="", text_color=self.t["muted"])
        if hasattr(self, "time_limit_input"):
            self.time_limit_input.delete(0, "end")
        if hasattr(self, "time_limit_frame"):
            self.time_limit_frame.grid_remove()
            self.time_limit_unit.configure(values=["minutes", "hours"])
            try:
                self.time_limit_unit.set("minutes")
            except Exception:
                pass

    def fill_recent_registered(self):
        if not hasattr(self, "recent_reg_box"):
            return
        t = self.t
        for child in self.recent_reg_box.winfo_children():
            child.destroy()
        newest = sorted(self.users, key=lambda u: u.get("registered_at", ""), reverse=True)[:6]
        if not newest:
            self.label(self.recent_reg_box, "No cards registered yet.", 12, color=t["muted"]).pack(pady=40)
            return
        for col, weight in enumerate((2, 2, 3, 1, 2)):
            self.recent_reg_box.grid_columnconfigure(col, weight=weight)
        for row, user in enumerate(newest):
            role = user["role"].title()
            role_color = t["blue"] if role.lower() == "student" else t["purple"]
            for col, (text, tint) in enumerate(((user["rfid_uid"], t["cyan"]),
                                                (user.get("student_number") or "", t["muted"]),
                                                (format_name_for_display(user), t["text"]),
                                                (role, role_color), (user["registered_at"], t["muted"]))):
                self.label(self.recent_reg_box, text, 10, False, tint, anchor="w")\
                    .grid(row=row * 2, column=col, sticky="ew", padx=6, pady=9)
            ctk.CTkFrame(self.recent_reg_box, height=1, fg_color=t["sep"], corner_radius=0)\
                .grid(row=row * 2 + 1, column=0, columnspan=4, sticky="ew")

    # ---- Registered Cards / Recent Taps pages ------------------------------------------
    def build_cards_page(self, page):
        page.grid_rowconfigure(0, weight=1)
        panel = self.card(page)
        panel.grid(row=0, column=0, sticky="nsew")
        self.tables["users"] = DataTable(self, panel, "users")
        self.finish_card(panel)

    def build_taps_page(self, page):
        page.grid_rowconfigure(0, weight=1)
        panel = self.card(page)
        panel.grid(row=0, column=0, sticky="nsew")
        self.tables["logs"] = DataTable(self, panel, "logs")
        self.finish_card(panel)

    # ---- Reports page ------------------------------------------------------------------
    def build_reports_page(self, page):
        t = self.t
        page.grid_columnconfigure(0, weight=3)
        page.grid_columnconfigure(1, weight=2)
        page.grid_rowconfigure(0, weight=1)

        stats = self.card(page)
        stats.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.card_title(stats, "Attendance breakdown", "Attendance totals and currently registered cards")\
            .pack(anchor="w", padx=21, pady=(18, 10))
        self.report_total = self.label(stats, "0 records", 24, True)
        self.report_total.pack(anchor="w", padx=21, pady=(0, 10))
        self.report_rows = {}
        for name, color in (("Completed visits", t["green"]), ("Still in", t["cyan"]),
                            ("Missing time out", t["amber"]), ("Overstay", t["red"]),
                            ("Registered students", t["blue"]), ("Registered visitors", t["purple"])):
            row = ctk.CTkFrame(stats, fg_color="transparent")
            row.pack(fill="x", padx=21, pady=7)
            top = ctk.CTkFrame(row, fg_color="transparent")
            top.pack(fill="x")
            self.label(top, name, 11, color=t["label"]).pack(side="left")
            count = self.label(top, "0", 11, True)
            count.pack(side="right")
            bar = ctk.CTkProgressBar(row, height=8, corner_radius=6, fg_color=t["panel_2"],
                                     progress_color=color)
            bar.pack(fill="x", pady=(5, 0))
            bar.set(0)
            self.report_rows[name] = (bar, count)
        self.finish_card(stats)

        side = ctk.CTkFrame(page, fg_color="transparent")
        side.grid(row=0, column=1, sticky="nsew")
        side.grid_columnconfigure(0, weight=1)
        export = self.card(side)
        export.grid(row=0, column=0, sticky="ew")
        self.card_title(export, "Export data", "Save the current data as a CSV file")\
            .pack(anchor="w", padx=21, pady=(18, 10))
        self.btn(export, "Export registered cards", command=lambda: self.export_csv("users"),
                 kind="primary", height=38).pack(fill="x", padx=21, pady=(0, 8))
        self.btn(export, "Export attendance records", command=lambda: self.export_csv("logs"),
                 height=38).pack(fill="x", padx=21, pady=(0, 8))
        self.btn(export, "Recalculate report", command=self.refresh_all, kind="ghost",
                 height=38).pack(fill="x", padx=21, pady=(0, 18))
        self.finish_card(export)

    def report_counts(self):
        logs = self.logs
        flags = [log.get("flag") for log in logs]
        return {
            "total": len(logs),
            "completed": sum(1 for log in logs if log.get("time_out")),
            "still_in": sum(1 for log in logs if not log.get("time_out") and not log.get("flag")),
            "missing": flags.count("MISSING_TIME_OUT"),
            "overstay": flags.count("OVERSTAY"),
            "students": sum(1 for user in self.users if user.get("role") == "student"),
            "visitors": sum(1 for user in self.users if user.get("role") == "visitor"),
            "registered_total": len(self.users),
        }

    def update_report(self):
        if not hasattr(self, "report_rows"):
            return
        counts = self.report_counts()
        total = counts["total"]
        self.report_total.configure(text=f"{total} record{'s' if total != 1 else ''}")
        mapping = {"Completed visits": "completed", "Still in": "still_in", "Missing time out": "missing",
                   "Overstay": "overstay", "Registered students": "students",
                   "Registered visitors": "visitors"}
        for name, key in mapping.items():
            bar, label = self.report_rows[name]
            label.configure(text=str(counts[key]))
            denominator = counts["registered_total"] if key in ("students", "visitors") else total
            bar.set(counts[key] / denominator if denominator else 0)

    def export_csv(self, kind):
        if kind == "users":
            rows, fields, default = self.users, [
                "rfid_uid", "student_number", "surname", "first_name", "middle_name",
                "name", "role", "is_temp", "registered_at"
            ], "registered_cards.csv"
        else:
            rows, fields, default = self.logs, [
                "student_number", "name", "role", "time_in", "time_out", "flag"
            ], "attendance_records.csv"
        if not rows:
            messagebox.showinfo("Nothing to export", "There are no records to export yet.", parent=self)
            return
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".csv", initialfile=default,
                                            filetypes=[("CSV file", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(rows)
        except OSError as error:
            messagebox.showerror("Export failed", str(error), parent=self)
            return
        messagebox.showinfo("Export complete", f"Saved {len(rows)} rows to:\n{path}", parent=self)

    # ---- Settings page -----------------------------------------------------------------
    def build_settings_page(self, page):
        t = self.t
        page.grid_columnconfigure(0, weight=1)

        server = self.card(page)
        server.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.settings_section_header(
            server, "▤", "Server connection", "Address of the Flask server (app.py)")\
            .pack(anchor="w", padx=21, pady=(18, 16))
        row = ctk.CTkFrame(server, fg_color="transparent")
        row.pack(fill="x", padx=21, pady=(0, 8))
        row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            row, text="↗", width=28, text_color=t["muted"],
            font=ctk.CTkFont(family="Segoe UI Symbol", size=16, weight="bold"))\
            .grid(row=0, column=0, padx=(0, 8))
        self.server_entry = self.entry(row, "http://127.0.0.1:5001", height=38)
        self.server_entry.insert(0, self.settings["server"])
        self.server_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.btn(row, "Save & Test", command=self.apply_server, kind="primary", width=128,
                 height=38).grid(row=0, column=2)
        self.settings_status = self.label(server, "", 10, color=t["muted"])
        self.settings_status.pack(anchor="w", padx=57, pady=(0, 16))
        self.finish_card(server)

        prefs = self.card(page)
        prefs.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.settings_section_header(
            prefs, "⚙", "Preferences", "Saved automatically to ui_settings.json")\
            .pack(anchor="w", padx=21, pady=(18, 12))
        grid = ctk.CTkFrame(prefs, fg_color="transparent")
        grid.pack(fill="x", padx=21, pady=(0, 18))
        grid.grid_columnconfigure(1, weight=1)
        self.label(grid, "Rows per page", 12, True, t["label"])\
            .grid(row=0, column=0, sticky="w", pady=6)
        self.page_size_var = tk.StringVar(value=str(self.page_size()))
        self.menu(grid, ["5", "8", "10", "15"], self.page_size_var, self.set_page_size, width=100)\
            .grid(row=0, column=1, sticky="e", pady=6)
        self.label(grid, "Appearance", 12, True, t["label"])\
            .grid(row=1, column=0, sticky="w", pady=6)
        selector = ctk.CTkFrame(grid, fg_color="transparent")
        selector.grid(row=1, column=1, sticky="e", pady=6)
        for theme_id, label in (
                ("dark", "Dark"), ("light", "Light"), ("maroon", "Maroon"), ("green", "Green")):
            selected = self.theme_mode == theme_id
            text = f"✓  {label}" if selected else label
            self.btn(
                selector, text,
                command=lambda mode=theme_id: self.after(
                    20, lambda: self.set_theme(mode)),
                kind="primary" if selected else "default",
                width=88, height=36,
            ).pack(side="left", padx=(0, 8))
        self.finish_card(prefs)

        about = self.card(page)
        about.grid(row=2, column=0, sticky="ew")
        self.settings_section_header(
            about, "i", "About", "RFID Attendance admin panel")\
            .pack(anchor="w", padx=21, pady=(18, 8))
        self.label(about, "Cards are registered here and the reader (app.py) records time in / time out. "
                          "Records older than the latest 30 are not shown.", 11, color=t["muted"],
                   wraplength=860, justify="left").pack(anchor="w", padx=95, pady=(0, 18))
        self.finish_card(about)

    def apply_server(self):
        url = self.server_entry.get().strip().rstrip("/")
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning("Invalid address", "The address must start with http:// or https://", parent=self)
            return
        self.settings["server"] = url
        save_settings(self.settings)
        data = self.api("GET", "/last-tap")
        if data is None:
            self.settings_status.configure(
                text="Saved, but the server did not respond.",
                text_color=self.status_text_color(self.t["red"]))
        else:
            self.settings_status.configure(
                text="Saved. Connected to the server.",
                text_color=self.status_text_color(self.t["green"]))
            self.refresh_all()

    def set_page_size(self, value):
        self.settings["page_size"] = int(value)
        save_settings(self.settings)
        for table in self.tables.values():
            table.page = 0
        self.render_everything()

    # ---- navigation ----------------------------------------------------------------------
    def navigate(self, item):
        self.active_nav = item
        self.style_nav()
        self.show_page(item)
        if item == "Register Card":
            self.uid_entry.focus_set()
        elif item == "Registered Cards":
            self.refresh_users()
        elif item in ("Recent Taps", "Reports"):
            self.refresh_logs()
        elif item == "Dashboard":
            self.refresh_all()

    # ---- Visitor time-limit toggle -------------------------------------------------------
    def _on_role_change(self):
        if not hasattr(self, "time_limit_frame"):
            return
        if self.role_var.get() == "visitor":
            self.time_limit_frame.grid()
            self.student_number_label.configure(text="Student Number (optional)")
        else:
            self.time_limit_frame.grid_remove()
            self.student_number_label.configure(text="Student Number (required)")

    # ---- server ----------------------------------------------------------------------------
    def api(self, method, path, body=None):
        self.last_api_error = None
        try:
            server = self.settings["server"].rstrip("/")
            response = requests.request(method, server + path, json=body, timeout=3)
            response.raise_for_status()
            self.set_server_status(True)
            return response.json()
        except requests.exceptions.HTTPError as error:
            self.last_api_error = error.response.status_code if error.response is not None else None
            self.set_server_status(True)
            return None
        except (requests.exceptions.RequestException, ValueError):
            self.set_server_status(False)
            return None

    def set_server_status(self, online):
        if not hasattr(self, "server_status_dot"):
            return
        t = self.t
        color = t["green"] if online else t["red"]
        self.server_status_dot.configure(text_color=color)
        self.server_status_text.configure(
            text="Server online" if online else "Server offline",
            text_color=self.status_text_color(color))
        if not online:
            self.set_reader_status("Server unavailable", t["red"])
        elif self.reader_status_text.cget("text") == "Server unavailable":
            self.set_reader_status("Reader not verified", t["amber"])

    def set_reader_status(self, text, color=None):
        color = color or self.t["amber"]
        self.reader_status_dot.configure(text_color=color)
        self.reader_status_text.configure(text=text, text_color=self.status_text_color(color))

    def start_capture(self):
        self.stop_capture_animation()
        data = self.api("POST", "/capture/start")
        if data is None:
            if self.last_api_error == 404:
                message = "This server does not support UID capture. Run app.py from this project folder."
            else:
                message = "Server unavailable. Start app.py from this project folder."
            self.capture_status.configure(text=message, text_color=self.status_text_color(self.t["red"]))
            return
        if not data.get("success"):
            self.capture_status.configure(text=data.get("message", "Capture is already active."),
                                          text_color=self.status_text_color(self.t["red"]))
            return
        self.capture_count = data["count"]
        self.set_button_state(self.capture_button, "disabled", text="Waiting for card...")
        self.capture_status.configure(text="PLEASE TAP YOUR RFID CARD", text_color=self.t["amber"])
        self.set_reader_status("Waiting for card", self.t["amber"])

    def stop_capture_animation(self):
        self.capture_animation_token += 1
        if hasattr(self, "capture_button"):
            self.set_button_state(
                self.capture_button, "normal",
                text="Capture UID",
                fg_color=self.t["panel_2"],
                hover_color=self.t["hover"],
                text_color=self.t["text"],
            )

    def animate_capture_success(self, token, step=0):
        if token != self.capture_animation_token or not self.capture_button.winfo_exists():
            return
        if step >= 6:
            self.stop_capture_animation()
            return

        bright = step % 2 == 0
        self.capture_button.configure(
            text="Card Read!" if bright else "Capture UID",
            fg_color=self.t["green"] if bright else self.t["panel_2"],
            hover_color=self.t["green"] if bright else self.t["hover"],
            text_color=self.t["primary_text"] if bright else self.t["text"],
        )
        self.after(140, lambda: self.animate_capture_success(token, step + 1))

    def poll_capture(self):
        now = time.monotonic()
        if self.capture_count is not None or now - self.last_status_check >= 5:
            self.last_status_check = now
            try:
                server = self.settings["server"].rstrip("/")
                response = requests.get(server + "/last-tap", timeout=1.5)
                response.raise_for_status()
                data = response.json()
                self.set_server_status(True)
                if self.last_seen_tap_count is None:
                    self.last_seen_tap_count = data["count"]
                elif data["count"] != self.last_seen_tap_count:
                    self.last_seen_tap_count = data["count"]
                    self.refresh_logs()
                if self.capture_count is not None and data["count"] != self.capture_count:
                    capture_status = data.get("capture_status")
                    if capture_status == "capture_success":
                        self.uid_entry.delete(0, "end")
                        self.uid_entry.insert(0, data["uid"])
                        self.capture_status.configure(
                            text="CARD READ SUCCESSFULLY",
                            text_color=self.status_text_color(self.t["green"])
                        )
                        self.set_reader_status("Card captured", self.t["green"])
                        self.capture_animation_token += 1
                        self.animate_capture_success(self.capture_animation_token)
                    elif capture_status == "card_already_registered":
                        self.capture_status.configure(
                            text="CARD ALREADY REGISTERED",
                            text_color=self.status_text_color(self.t["red"])
                        )
                        self.set_reader_status("Card already registered", self.t["red"])
                    else:
                        self.capture_status.configure(
                            text=data.get("capture_message") or "Card read failed.",
                            text_color=self.status_text_color(self.t["red"]),
                        )
                    self.capture_count = None
                    self.set_button_state(self.capture_button, "normal", text="Capture UID")
            except (requests.exceptions.RequestException, ValueError, KeyError):
                self.set_server_status(False)
                if self.capture_count is not None:
                    self.capture_status.configure(
                        text="Server unavailable. Check app.py.",
                        text_color=self.status_text_color(self.t["red"]))
                    try:
                        requests.post(
                            self.settings["server"].rstrip("/") + "/capture/cancel",
                            timeout=1.5,
                        )
                    except requests.exceptions.RequestException:
                        self.capture_status.configure(
                            text="Server unavailable. Capture cancellation was not confirmed.",
                            text_color=self.status_text_color(self.t["red"]),
                        )
                    self.capture_count = None
                    self.set_button_state(self.capture_button, "normal", text="Capture UID")
        self.after(700, self.poll_capture)

    # ---- data actions ----------------------------------------------------------------------
    def save_user(self):
        uid = "".join(self.uid_entry.get().split()).upper()
        role = self.role_var.get()
        surname = self.surname_entry.get().strip()
        first_name = self.first_name_entry.get().strip()
        middle_name = self.middle_name_entry.get().strip()
        student_number = self.student_number_entry.get().strip()
        name = " ".join(part for part in (surname, first_name, middle_name) if part)
        if not uid or not name:
            messagebox.showwarning("Missing information", "Capture or enter a card UID and complete the required name fields.", parent=self)
            return
        if not surname or not first_name:
            messagebox.showwarning("Missing information", "Surname and first name are required.", parent=self)
            return
        if role == "student" and not student_number:
            messagebox.showwarning("Missing information", "Student number is required for students.", parent=self)
            return
        body = {
            "uid": uid, "role": role, "name": name, "surname": surname,
            "first_name": first_name, "middle_name": middle_name,
            "student_number": student_number or None,
        }
        # Add time limit for visitor cards
        if role == "visitor":
            limit_text = self.time_limit_input.get().strip() if hasattr(self, "time_limit_input") else ""
            if limit_text:
                try:
                    val = int(limit_text)
                    unit = self.time_limit_unit.get() if hasattr(self, "time_limit_unit") else "minutes"
                    if val < 1:
                        raise ValueError
                    body["time_limit_minutes"] = val if unit == "minutes" else val * 60
                except ValueError:
                    messagebox.showwarning("Invalid time limit", "Please enter a valid number for the time limit.", parent=self)
                    return
        data = self.api("POST", "/users", body)
        if data is None:
            messagebox.showerror("Server unavailable", "Could not save the card. Check that app.py is running.", parent=self)
        elif data.get("success"):
            messagebox.showinfo("Card saved", data["message"], parent=self)
            self.clear_form()
            self.refresh_users()
            saved = next((u for u in self.users if u.get("rfid_uid") == body["uid"]), None)
            if saved and saved.get("role") == "student" and messagebox.askyesno(
                    "Mobile app access",
                    "Issue a mobile app activation code for this student now?\n\n"
                    "You can also do this later from Registered Cards.", parent=self):
                self.issue_activation_code(saved)
        else:
            messagebox.showerror("Card not saved", data.get("message", "Please check the card details."), parent=self)

    # ---- mobile app activation codes --------------------------------------------------
    @staticmethod
    def admin_key():
        """The server's ADMIN_API_KEY: from the environment, else .admin_api_key next to this file."""
        key = os.environ.get("ADMIN_API_KEY", "").strip()
        if key:
            return key
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".admin_api_key")) as f:
                return f.read().strip()
        except OSError:
            return ""

    def admin_api(self, method, path, body=None):
        """Call /api/v1/admin/*. Returns (data, error_message)."""
        key = self.admin_key()
        if not key:
            return None, ("No admin key found. Put the server's ADMIN_API_KEY in a file named "
                          ".admin_api_key next to app_ui.py, or set ADMIN_API_KEY before starting the UI.")
        server = self.settings["server"].rstrip("/")
        try:
            response = requests.request(method, f"{server}/api/v1/admin{path}", json=body, timeout=5,
                                        headers={"X-Admin-Key": key})
        except requests.exceptions.RequestException:
            self.set_server_status(False)
            return None, "The server did not respond. Check that app.py is running."
        self.set_server_status(True)
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.ok:
            return data, None
        error = data.get("error", {}) if isinstance(data, dict) else {}
        if response.status_code in (401, 403):
            return None, "The admin key was rejected. It must match the ADMIN_API_KEY the server was started with."
        return None, error.get("message") or f"Server error ({response.status_code})."

    def issue_activation_code(self, user):
        student_number = (user.get("student_number") or "").strip()
        # The admin search matches the mobile profile's number or the stored name, and a new card has
        # no profile yet, so try the number, then the surname, then the unfiltered list.
        student = None
        for term in (student_number, (user.get("surname") or "").strip(), ""):
            if term is None or (term == "" and student is not None):
                continue
            data, error = self.admin_api("GET", f"/students?q={requests.utils.quote(term)}")
            if error:
                messagebox.showerror("Activation code", error, parent=self)
                return
            student = next((s for s in data.get("items", []) if s["user_id"] == user["id"]), None)
            if student is not None:
                break
        if student is None:
            messagebox.showerror("Activation code", "This student was not found on the server.", parent=self)
            return

        if student["claimed"]:
            if not messagebox.askyesno(
                    "Replace mobile app account",
                    f"{user.get('name')} already has a mobile app account.\n\n"
                    "Issuing a new code deletes that account and signs them out. They will set a new "
                    "password when they activate again. Continue?", icon="warning", parent=self):
                return
            _, error = self.admin_api("POST", f"/students/{user['id']}/reset-account")
            if error:
                messagebox.showerror("Activation code", error, parent=self)
                return

        if not student["has_profile"]:
            if not student_number:
                messagebox.showerror("Activation code",
                                     "This student has no student number. Students sign in to the app with "
                                     "their student number, so assign one first.", parent=self)
                return
            _, error = self.admin_api("PUT", f"/students/{user['id']}/profile",
                                      {"student_number": student_number})
            if error:
                messagebox.showerror("Activation code", error, parent=self)
                return

        data, error = self.admin_api("POST", f"/students/{user['id']}/claim-code", {})
        if error:
            messagebox.showerror("Activation code", error, parent=self)
            return
        self.show_activation_code(user, data)

    def show_activation_code(self, user, data):
        t = self.t
        code = data["claim_code"]
        expires = (data.get("expires_at") or "").replace("T", " ")[:16]
        dialog = ctk.CTkToplevel(self)
        dialog.title("Activation code")
        dialog.transient(self)
        dialog.grab_set()
        dialog.geometry("460x400")
        dialog.resizable(False, False)
        dialog.grid_columnconfigure(0, weight=1)

        self.label(dialog, "Mobile app activation code", 16, True)\
            .grid(row=0, column=0, sticky="w", padx=24, pady=(22, 2))
        self.label(dialog, user.get("name", ""), 11, color=t["muted"])\
            .grid(row=1, column=0, sticky="w", padx=24)

        box = ctk.CTkFrame(dialog, fg_color=t["entry"], corner_radius=12,
                           border_width=1, border_color=t["ctrl_border"])
        box.grid(row=2, column=0, sticky="ew", padx=24, pady=(16, 0))
        box.grid_columnconfigure(1, weight=1)
        for row, (label, value, size) in enumerate((("Student number", data.get("student_number", ""), 14),
                                                     ("Activation code", code, 24))):
            self.label(box, label, 10, True, t["label"]).grid(row=row, column=0, sticky="w",
                                                             padx=(16, 12), pady=(14 if row == 0 else 6, 6))
            ctk.CTkLabel(box, text=value, text_color=t["cyan"] if row else t["text"],
                         font=ctk.CTkFont(family="Menlo", size=size, weight="bold"))\
                .grid(row=row, column=1, sticky="w", pady=(14 if row == 0 else 6, 6))
        ctk.CTkFrame(box, height=8, fg_color="transparent").grid(row=2, column=0)

        steps = ("In the PULSE app, choose Claim account and enter the student number, this code "
                 "and a new password.\n\n"
                 f"The code works once and expires {expires or 'in 72 hours'}. Give it to the student "
                 "in person. It is not shown again; issue a new one if it is lost.")
        self.label(dialog, steps, 10, color=t["muted"], justify="left", wraplength=410)\
            .grid(row=3, column=0, sticky="w", padx=24, pady=(14, 0))

        buttons = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons.grid(row=4, column=0, sticky="e", padx=24, pady=(18, 20))

        def copy():
            dialog.clipboard_clear()
            dialog.clipboard_append(code)
            copy_button.configure(text="Copied")

        copy_button = self.btn(buttons, "Copy code", command=copy, width=110, height=36)
        copy_button.pack(side="left", padx=(0, 10))
        self.btn(buttons, "Done", command=dialog.destroy, kind="primary", width=90, height=36).pack(side="left")

    def edit_student(self, user):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit student name")
        dialog.transient(self)
        dialog.grab_set()
        dialog.geometry("440x340")
        dialog.grid_columnconfigure(1, weight=1)
        self.label(dialog, "Correct student information", 16, True)\
            .grid(row=0, column=0, columnspan=2, sticky="w", padx=22, pady=(20, 6))
        self.label(dialog, f"Student number: {user.get('student_number') or 'not assigned'}", 10,
                   color=self.t["muted"]).grid(row=1, column=0, columnspan=2, sticky="w", padx=22, pady=(0, 14))

        words = user.get("name", "").split()
        legacy_first = words[0] if words else ""
        legacy_surname = words[-1] if len(words) > 1 else ""
        legacy_middle = " ".join(words[1:-1]) if len(words) > 2 else ""
        surname = user.get("surname") or legacy_surname
        first_name = user.get("first_name") or legacy_first
        middle_name = user.get("middle_name") or legacy_middle
        entries = {}
        for row, (key, label, value) in enumerate((
                ("surname", "Surname", surname),
                ("first_name", "First name", first_name),
                ("middle_name", "Middle name", middle_name)), start=2):
            self.field_label(dialog, label).grid(row=row, column=0, sticky="w", padx=(22, 12), pady=7)
            entry = self.entry(dialog, label, height=36)
            entry.insert(0, value)
            entry.grid(row=row, column=1, sticky="ew", padx=(0, 22), pady=7)
            entries[key] = entry

        def save():
            fields = {key: entry.get().strip() for key, entry in entries.items()}
            if not fields["surname"] or not fields["first_name"]:
                messagebox.showwarning("Missing information", "Surname and first name are required.", parent=dialog)
                return
            result = self.api("PATCH", f"/users/{user['id']}", fields)
            if result is None:
                messagebox.showerror("Update failed", "The server did not respond.", parent=dialog)
            elif not result.get("success"):
                messagebox.showerror("Update failed", result.get("message", "Student name was not updated."), parent=dialog)
            else:
                dialog.destroy()
                self.refresh_all()
                messagebox.showinfo("Student updated", result["message"], parent=self)

        self.btn(dialog, "Cancel", command=dialog.destroy, width=90, height=36)\
            .grid(row=5, column=0, padx=(22, 8), pady=(16, 20), sticky="e")
        self.btn(dialog, "Save changes", command=save, kind="primary", width=132, height=36)\
            .grid(row=5, column=1, padx=(0, 22), pady=(16, 20), sticky="e")

    def delete_card(self, uid):
        if not uid:
            messagebox.showwarning("No card selected", "Select a registered card before deleting.", parent=self)
            return False
        user = next((item for item in self.users if item.get("rfid_uid") == uid), None)
        message = f"Delete card {uid} and its attendance history?"
        if user and user.get("role") == "student":
            message += (
                "\n\nThis also deletes the student's mobile app login. They will be signed out "
                "and cannot sign in again until a new claim code is issued for their new card."
            )
        if not messagebox.askyesno("Delete card", message, icon="warning", parent=self):
            return False
        result = self.api("DELETE", f"/users/{uid}")
        if result is None:
            messagebox.showerror("Server unavailable", "The card could not be deleted.", parent=self)
            return False
        self.refresh_all()
        return True

    def refresh_users(self):
        data = self.api("GET", "/users")
        if data is not None:
            self.users = data
            self.render_everything()

    def refresh_logs(self):
        data = self.api("GET", "/logs")
        if data is not None:
            self.logs = data
            count = self.api("GET", "/today-count")
            if count is not None:
                self.today_count = count.get("count", 0)
            self.render_everything()

    def refresh_all(self):
        users = self.api("GET", "/users")
        if users is not None:
            self.users = users
        logs = self.api("GET", "/logs")
        if logs is not None:
            self.logs = logs
            count = self.api("GET", "/today-count")
            if count is not None:
                self.today_count = count.get("count", 0)
        self.render_everything()

    def render_everything(self):
        self.update_dashboard()
        self.update_report()
        self.fill_recent_registered()
        for table in self.tables.values():
            table.render()


if __name__ == "__main__":
    app = RfidApp()
    app.state("zoomed")
    app.mainloop()