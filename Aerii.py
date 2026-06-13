"""
Aerii - a notes app with a built-in grammar checker, an assistant, customizable designer, a message/story/article/etc publisher, a meeting room, and a weekly timetable.

Plain Python / Tkinter, no third-party dependencies.

Run with:
    python Aerii_app.py

    Data (notes + timetable) is saved to 'Aerii_data.json' next to this 
    file, and reloaded automatically the next time you start the app.
    """

import datetime
import json
import os
import re
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox, colorchooser, simpledialog

    # Ensure imported modules are recognized by linters even if used later dynamically
_ = json


def generate_meet_link(title):
    """Generate a Google Meet-like link based on the title."""
    import uuid
    slug = "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")
    slug = "-".join(slug.split("-")[:3])  # Keep first 3 words
    if not slug:
        slug = str(uuid.uuid4())[:8]
    return f"https://meet.google.com/{slug}"

# ------------------------------------------------------------------- #
# Colours / fonts — these are *defaults*. They are reassigned at
# startup (and whenever the user changes Appearance settings) by
# apply_theme_globals(), and every tab is rebuilt so new widgets pick
# up the current values.
# ------------------------------------------------------------------ #
 
PAPER = "#fee7f0"
PANEL = "#f992a6"
LINE = "#e4ddc9"
INK = "#2a2a2e"
INK_SOFT = "#797568"
ACCENT = "#3a5a78"
ACCENT_SOFT = "#e7eef3"
RED = "#b8472a"
RED_SOFT = "#fbeae3"
 
FONT_TITLE = ("Georgia", 16, "bold")
FONT_BODY = ("Georgia", 12)
FONT_UI = ("Segoe UI", 10)
FONT_UI_BOLD = ("Segoe UI", 10, "bold")
FONT_MONO = ("Consolas", 10)
 
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Aerii_data.json")
 
# ------------------------------------------------------------------ #
# Appearance themes
# ------------------------------------------------------------------ #
 
THEMES = {
    "Paper": {
        "paper": "#f7f3ea", "panel": "#fffdf8", "line": "#e4ddc9",
        "ink": "#2a2a2e", "ink_soft": "#797568",
        "accent": "#3a5a78", "accent_soft": "#e7eef3",
        "red": "#b8472a", "red_soft": "#fbeae3",
    },
    "Midnight": {
        "paper": "#1e1f24", "panel": "#262830", "line": "#383b45",
        "ink": "#e8e6e1", "ink_soft": "#9a98a8",
        "accent": "#7aa6d4", "accent_soft": "#2d3a4d",
        "red": "#e08a6f", "red_soft": "#3a2a28",
    },
    "Slate": {
        "paper": "#eef1f4", "panel": "#ffffff", "line": "#dde3e8",
        "ink": "#2b3038", "ink_soft": "#7c8694",
        "accent": "#3d6b8a", "accent_soft": "#e1ebf1",
        "red": "#b8472a", "red_soft": "#fbeae3",
    },
    "Sage": {
        "paper": "#f1f4ed", "panel": "#fdfdf8", "line": "#dde4d3",
        "ink": "#2e342a", "ink_soft": "#7d8770",
        "accent": "#5b7553", "accent_soft": "#e3ead9",
        "red": "#b8472a", "red_soft": "#fbeae3",
    },
    "Sunset": {
        "paper": "#fbf1e8", "panel": "#fffaf3", "line": "#f0ddc9",
        "ink": "#3a2a22", "ink_soft": "#9c7f6c",
        "accent": "#c9712f", "accent_soft": "#fbe7d2",
        "red": "#b8472a", "red_soft": "#fbeae3",
    },
}
 
FONT_CHOICES_BODY = ["Georgia", "Times New Roman", "Garamond", "Palatino Linotype", "Cambria", "Verdana"]
FONT_CHOICES_UI = ["Segoe UI", "Helvetica", "Arial", "Verdana", "Tahoma", "Calibri"]
 
DEFAULT_SETTINGS = {
    "theme_name": "Paper",
    "custom_colors": dict(THEMES["Paper"]),
    "body_font": "Georgia",
    "ui_font": "Segoe UI",
    "base_size": 12,
}
 
 
def apply_theme_globals(app):
    """Recompute the global colour/font constants from the user's settings."""
    global PAPER, PANEL, LINE, INK, INK_SOFT, ACCENT, ACCENT_SOFT, RED, RED_SOFT
    global FONT_TITLE, FONT_BODY, FONT_UI, FONT_UI_BOLD, FONT_MONO
 
    settings = app.data.get("settings", DEFAULT_SETTINGS)
    theme_name = settings.get("theme_name", "Paper")
    if theme_name == "Custom":
        colors = settings.get("custom_colors") or THEMES["Paper"]
    else:
        colors = THEMES.get(theme_name, THEMES["Paper"])

    PAPER = colors["paper"]
    PANEL = colors["panel"]
    LINE = colors["line"]
    INK = colors["ink"]
    INK_SOFT = colors["ink_soft"]
    ACCENT = colors["accent"]
    ACCENT_SOFT = colors["accent_soft"]
    RED = colors["red"]
    RED_SOFT = colors["red_soft"]

    body_font = settings.get("body_font", "Georgia")
    ui_font = settings.get("ui_font", "Segoe UI")
    size = settings.get("base_size", 12)

    FONT_TITLE = (body_font, size + 4, "bold")
    FONT_BODY = (body_font, size)
    FONT_UI = (ui_font, size - 2)
    FONT_UI_BOLD = (ui_font, size - 2, "bold")
    FONT_MONO = ("Consolas", size - 2)

# ------------------------------------------------------------------- #
# Grammar engine - small, local, rule-based
# ------------------------------------------------------------------- #
SPELLING_FIXES = {
    "teh": "the",
    "recieve": "receive",
    "recieved": "received",
    "recieves": "receives",
    "definately": "definitely",
    "definatly": "definitely",
    "seperate": "separate",
    "seperately": "separately",
    "seperation": "separation",
    "seperated": "separated",
    "occured": "occurred",
    "untill": "until",
    "wich": "which",
    "thier": "their",
    "begining": "beginning",
    "goverment": "government",
    "becuase": "because",
    "freind": "friend",
    "accross": "across",
    "arguement": "argument",
    "basicly": "basically",
    "calender": "calendar",
    "comming": "coming",
    "commited": "committed",
    "enviroment": "environment",
    "happend": "happened",
    "tommorow": "tomorrow",
    "writting": "writing",
    "noone": "no one",
    "eachother": "each other",
    "intresting": "interesting",
    "adress": "address",
    "dont": "don't",
    "doesnt": "doesn't",
    "didnt": "didn't",
    "cant": "can't",
    "wont": "won't",
    "shouldnt": "shouldn't",
    "wouldnt": "wouldn't",
    "couldnt": "couldn't",
    "isnt": "isn't",
    "arent": "aren't",
    "wasnt": "wasn't",
    "werent": "weren't",
    "hasnt": "hasn't",
    "havent": "haven't",
    "hadnt": "hadn't",
    "shouldve": "should've",
    "wouldve": "would've",
    "couldve": "could've",
    "im": "I'm",
    "youre": "you're",
    "hes": "he's",
    "shes": "she's",
    "its": "it's",
    "we're": "we're",
    "they're": "they're",
    "ive": "I've",
    "youve": "you've",
}


def find_issues(text):
    """Return a list of dicts describing grammar/spelling issues in the text.

    Each issue contains: start, end, original, suggestion, message, type
    """
    issues = []

    def overlaps(start, end):
        return any(start < i["end"] and end > i["start"] for i in issues)

    def add(start, end, suggestion, message, kind):
        # normalize bounds
        if start >= end:
            return
        original = text[start:end]
        if suggestion == original:
            return
        if overlaps(start, end):
            return
        issues.append(
            {
                "start": start,
                "end": end,
                "original": original,
                "suggestion": suggestion,
                "message": message,
                "type": kind,
            }
        )

    # 1. misspellings / common typos
    for wrong, right in SPELLING_FIXES.items():
        for m in re.finditer(r"\b" + re.escape(wrong) + r"\b", text, re.IGNORECASE):
            add(m.start(), m.end(), right, "possible spelling slip", "spelling")

    # 2. doubled spaces -> suggest single space
    for m in re.finditer(r" {2,}", text):
        add(m.start(), m.end(), " ", "extra space", "spacing")

    # 3. repeated words, e.g. "the the" -> suggest single word
    for m in re.finditer(r"\b(\w+)\s+\1\b", text, re.IGNORECASE):
        add(m.start(), m.end(), m.group(1), "repeated word", "repetition")

    # 4. lone lowercase "i" -> suggest capital I
    for m in re.finditer(r"\bi\b", text):
        add(m.start(), m.end(), "I", 'Capitalize the pronoun "I"', "capitalization")

    # 5. "a" vs "an" before vowel
    for m in re.finditer(r"\b(a|an)\s+([aeiouAEIOU])", text):
        correct = "an" if m.group(1).lower() == "a" else "a"
        # suggestion replaces the article only
        span_start = m.start(1)
        span_end = m.end(1)
        add(span_start, span_end, correct, 'Use "' + correct + '" before a vowel sound', "article")

    # 6. capitalize start of sentences
    for m in re.finditer(r"(^|[.!?]\s+)([a-z])", text):
        start = m.start(2)
        add(start, start + 1, m.group(2).upper(), "Start a sentence with a capital", "capitalization")

    issues.sort(key=lambda i: i["start"])
    return issues
# ------------------------------------------------------------------- #
# Timetable Data
# ------------------------------------------------------------------- #

# ------------------------------------------------------------------- #
# Timetable Data
# ------------------------------------------------------------------- #

WEEKDAYS: list[str] = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
HOURS = list(range(24)) # 0-24

CATEGORIES = [
    ("Study", "#3A5A78"),
    ("Work", "#8C5E58"),
    ("Personal", "#5B7553"),
    ("Health", "#B8472A"),
    ("Social", "#C9A227"),
    ("Break", "#8A8378"),
    ("Other", "#6A5A78"),
]
CATEGORY_NAMES = [c[0] for c in CATEGORIES]
CATEGORY_COLOURS = dict(CATEGORIES)

def format_hour(h):
    period = "am" if h < 12 else "pm"
    display = 12 if h % 12 == 0 else h % 12
    return f"{display} {period}"


# ------------------------------------------------------------------- #
# Persistence
# ------------------------------------------------------------------- #

DEFAULT_DATA = {
            "notes": [
                {
                    "id": 1,
                    "title": "Welcome!",
                    "content": ("This is Aerii, a notebook that proofreads itself. Enjoy! :D\n\n"
                    "Start typing on the left, If a sentence needs a fix, it will "
                    "be undelined in red and listed in the panel on the right, "
                    "just like a teacher's red pen. Select a mark and click Fix, "
                    "or click Fix All to clear everything at once.\n\n"
                    "Switch to the timetable tab to plan your week, and the customization tab to change the app's look and feel.\n\n"
                    ),
                },
                {
                    "id": 2,
                    "title": "Meeting notes",
                    "content": (
                        "i think the the project deadline is tommorow. which tasks are"
                        "still pending? Don't forget to send a invoice to the client. "
                        "we should also follow up with the design team."
                    ),
                }
            ],
            "events": {
                "Mon-9": {"title": "Algorithms lecture", "category": "Study"},
                "Mon-16": {"title": "Results", "category": "Study"},
                "Mon-14": {"title": "Team standup", "category": "Work"},
                "Wed-9": {"title": "Algorithms lecture", "category": "Study"},
                "Wed-13": {"title": "Lunch with Priya", "category": "Social"},
                "Thu-18": {"title": "Gym", "category": "Health"},
                "Fri-20": {"title": "Dinner with friends", "category": "Social"},
                "Sat-11": {"title": "Laundry + groceries", "category": "Personal"}
            },
            "meetings": [],
            "chat_rooms": {"General": []},
            "published": [],
            "settings": dict(DEFAULT_SETTINGS),
            "next_note_id": 3,
            "next_meeting_id": 1,
            "next_publish_id": 1,
        }

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            data.setdefault("notes", [])
            data.setdefault("events", {})
            data.setdefault("meetings", [])
            data.setdefault("chat_rooms", {"General": []})
            data.setdefault("published", [])
            data.setdefault("settings", dict(DEFAULT_SETTINGS))
            data.setdefault("next_note_id", (max([n["id"] for n in data["notes"]], default=0) + 1))
            data.setdefault("next_meeting_id", (max([m.get("id", 0) for m in data.get("meetings", [])], default=0) + 1))
            data.setdefault("next_publish_id", (max([p.get("id", 0) for p in data.get("published", [])], default=0) + 1))
            return data
        except (json.JSONDecodeError, OSError):
            pass
    return json.loads(json.dumps(DEFAULT_DATA)) # deep copy


def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as exc:
        print(f"Could not save data: {exc}")

# ------------------------------------------------------------------------- #
# Notes tab
# ------------------------------------------------------------------------- #

class NotesTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.notes = app.data["notes"]
        self.current_index = None
        self.current_issues = []

        self.configure(style="Paper.TFrame")

        # ---- left: note list ----
        left = ttk.Frame(self, style="Panel.TFrame", width=200)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        ttk.Button(left, text="+ New note", command=self.new_note).pack(
            fill="x", padx=10, pady=10
        )

        self.note_listbox = tk.Listbox(
            left,
            font=FONT_UI,
            bg=PANEL,
            fg=INK,
            highlightthickness="0",
            relief="flat",
            selectbackground=ACCENT_SOFT,
            selectforeground=INK,
        )
        self.note_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.note_listbox.bind("<<ListboxSelect>>", self.on_select_note)

        ttk.Button(left, text="Delete note", command=self.delete_note).pack(
            fill="x", padx=10, pady=(0, 10)
        )

        # ---- middle: editor ----
        middle = ttk.Frame(self, style="Paper.TFrame")
        middle.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        self.title_var = tk.StringVar()
        title_entry = ttk.Entry(middle, textvariable=self.title_var, font=FONT_TITLE)
        title_entry.pack(fill="x", pady=(0, 10))
        title_entry.bind("<KeyRelease>", self.on_title_change)

        text_frame = ttk.Frame(middle, style ="Paper.TFrame")
        text_frame.pack(fill="both", expand=True)

        self.text = tk.Text(
            text_frame,
            font=FONT_BODY,
            wrap="word",
            bg=PANEL,
            fg=INK,
            relief="flat",
            padx=10,
            pady=10,
            undo=True,
        )
        self.text.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(text_frame, command=self.text.yview)
        scrollbar.pack(side="right", fill="y")
        self.text.configure(yscrollcommand=scrollbar.set)
        self.text.tag_configure("issue", underline=True, foreground=RED)
        self.text.bind("<KeyRelease>", self.on_text_change)

        self.wordcount_var = tk.StringVar(value="0 words")
        ttk.Label(middle, textvariable=self.wordcount_var, font=FONT_MONO, foreground=INK_SOFT).pack(
            anchor="e", pady=(6, 0))

        # ---- right: proofreading marks ----
        right = ttk.Frame(self, style="Panel.TFrame", width=270)
        right.pack(side="left", fill="y")
        right.pack_propagate(False)

        ttk.Label(
            right, text="PROOFREADING MARKS", font=FONT_UI_BOLD, foreground=RED, background=PANEL
        ).pack(anchor="w", padx=12, pady=(12,6))

        self.issues_listbox = tk.Listbox(
            right,
            font=FONT_UI,
            bg=PANEL,
            fg=INK,
            highlightthickness=0,
            relief="flat",
            selectbackground=RED_SOFT,
            selectforeground=INK,
        )
        self.issues_listbox.pack(fill="both", expand=True, padx=12)

        btn_row = ttk.Frame(right, style="Panel.TFrame")
        btn_row.pack(fill="x", padx=12, pady=10)
        ttk.Button(btn_row, text="Fix selected", command=self.fix_selected).pack(
            side="left", expand=True, fill="x", padx=(0, 4)
        )
        ttk.Button(btn_row, text="Fix all", command=self.fix_all).pack(
            side="left", expand=True, fill="x", padx=(4, 0)
        )
 
        # ---- populate ----
        self.refresh_note_list()
        if self.notes:
            self.note_listbox.selection_set(0)
            self.load_note(0)
 
    # -------------------------------------------------------------- #
 
    def refresh_note_list(self):
        self.note_listbox.delete(0, "end")
        for note in self.notes:
            title = note["title"].strip() or "Untitled note"
            self.note_listbox.insert("end", title)
 
    def on_select_note(self, _event):
        selection = self.note_listbox.curselection()
        if not selection:
            return
        self.save_current_note()
        self.load_note(selection[0])
 
    def load_note(self, index):
        self.current_index = index
        note = self.notes[index]
        self.title_var.set(note["title"])
        self.text.delete("1.0", "end")
        self.text.insert("1.0", note["content"])
        self.check_grammar()
 
    def save_current_note(self):
        if self.current_index is None:
            return
        note = self.notes[self.current_index]
        note["title"] = self.title_var.get()
        note["content"] = self.text.get("1.0", "end-1c")
 
    def new_note(self):
        self.save_current_note()
        note = {"id": self.app.data["next_note_id"], "title": "Untitled note", "content": ""}
        self.app.data["next_note_id"] += 1
        self.notes.insert(0, note)
        self.refresh_note_list()
        self.note_listbox.selection_clear(0, "end")
        self.note_listbox.selection_set(0)
        self.load_note(0)
 
    def delete_note(self):
        if self.current_index is None:
            return
        if not messagebox.askyesno("Delete note", "Delete this note?"):
            return
        del self.notes[self.current_index]
        self.current_index = None
        self.refresh_note_list()
        if self.notes:
            self.note_listbox.selection_set(0)
            self.load_note(0)
        else:
            self.title_var.set("")
            self.text.delete("1.0", "end")
            self.issues_listbox.delete(0, "end")
            self.current_issues = []
 
    def on_title_change(self, _event):
        if self.current_index is None:
            return
        self.notes[self.current_index]["title"] = self.title_var.get()
        sel = self.note_listbox.curselection()
        idx = sel[0] if sel else self.current_index
        self.note_listbox.delete(idx)
        self.note_listbox.insert(idx, self.title_var.get().strip() or "Untitled note")
        self.note_listbox.selection_set(idx)
 
    def on_text_change(self, _event):
        self.save_current_note()
        self.check_grammar()
 
    # -------------------------------------------------------------- #
 
    def check_grammar(self):
        content = self.text.get("1.0", "end-1c")
        self.current_issues = find_issues(content)
 
        # word count
        words = content.split()
        self.wordcount_var.set(f"{len(words)} words")
 
        # highlight
        self.text.tag_remove("issue", "1.0", "end")
        for issue in self.current_issues:
            start = f"1.0+{issue['start']}c"
            end = f"1.0+{issue['end']}c"
            self.text.tag_add("issue", start, end)
 
        # issue list
        self.issues_listbox.delete(0, "end")
        if not self.current_issues:
            self.issues_listbox.insert("end", "No marks. Clean copy.")
            self.issues_listbox.configure(fg=INK_SOFT)
        else:
            self.issues_listbox.configure(fg=INK)
            for issue in self.current_issues:
                label = f"[{issue['type']}]  {issue['original']!r} -> {issue['suggestion']!r}"
                self.issues_listbox.insert("end", label)
 
    def fix_selected(self):
        if not self.current_issues:
            return
        selection = self.issues_listbox.curselection()
        if not selection:
            messagebox.showinfo("Fix selected", "Select a mark from the list first.")
            return
        issue = self.current_issues[selection[0]]
        self.apply_fix(issue)
 
    def fix_all(self):
        if not self.current_issues:
            return
        content = self.text.get("1.0", "end-1c")
        for issue in sorted(self.current_issues, key=lambda i: i["start"], reverse=True):
            content = content[: issue["start"]] + issue["suggestion"] + content[issue["end"] :]
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.save_current_note()
        self.check_grammar()
 
    def apply_fix(self, issue):
        content = self.text.get("1.0", "end-1c")
        new_content = content[: issue["start"]] + issue["suggestion"] + content[issue["end"] :]
        self.text.delete("1.0", "end")
        self.text.insert("1.0", new_content)
        self.save_current_note()
        self.check_grammar()
 
 
# ------------------------------------------------------------------ #

# ------------------------------------------------------------------ #
 
class TimetableTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.events = app.data["events"]
        self.cell_buttons = {}
 
        self.configure(style="Paper.TFrame")
 
        header = ttk.Frame(self, style="Paper.TFrame")
        header.pack(fill="x", padx=16, pady=(16, 8))
 
        ttk.Label(header, text="Week plan", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            side="left"
        )
 
        legend = ttk.Frame(header, style="Paper.TFrame")
        legend.pack(side="right")
        for name, color in CATEGORIES:
            chip = tk.Frame(legend, bg=color, width=10, height=10)
            chip.pack(side="left", padx=(10, 3), pady=4)
            ttk.Label(legend, text=name, font=FONT_MONO, background=PAPER, foreground=INK_SOFT).pack(
                side="left"
            )
 
        grid_frame = ttk.Frame(self, style="Paper.TFrame")
        grid_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))
 
        # corner
        tk.Label(grid_frame, text="", bg=PANEL, width=6).grid(row=0, column=0, sticky="nsew")
 
        # day headers
        for c, day in enumerate(WEEKDAYS, start=1):
            tk.Label(
                grid_frame,
                text=day,
                font=FONT_UI_BOLD,
                bg=PANEL,
                fg=INK,
                relief="flat",
                bd=1,
                padx=4,
                pady=4,
            ).grid(row=0, column=c, sticky="nsew", padx=1, pady=1)
 
        # hour rows
        for r, hour in enumerate(HOURS, start=1):
            tk.Label(
                grid_frame,
                text=format_hour(hour),
                font=FONT_MONO,
                bg=PANEL,
                fg=INK_SOFT,
                anchor="e",
                padx=6,
            ).grid(row=r, column=0, sticky="nsew", padx=1, pady=1)
 
            for c, day in enumerate(WEEKDAYS, start=1):
                btn = tk.Button(
                    grid_frame,
                    text="",
                    font=FONT_UI,
                    bg=PANEL,
                    fg=INK,
                    relief="flat",
                    bd=1,
                    wraplength=90,
                    justify="left",
                    command=lambda d=day, h=hour: self.open_cell(d, h),
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=1, pady=1, ipady=6)
                self.cell_buttons[(day, hour)] = btn
 
        for c in range(len(WEEKDAYS) + 1):
            grid_frame.columnconfigure(c, weight=1, uniform="day")
        for r in range(len(HOURS) + 1):
            grid_frame.rowconfigure(r, weight=1)
 
        self.refresh_all_cells()
 
    def refresh_all_cells(self):
        for (day, hour), btn in self.cell_buttons.items():
            self.refresh_cell(day, hour)
 
    def refresh_cell(self, day, hour):
        key = f"{day}-{hour}"
        btn = self.cell_buttons[(day, hour)]
        event = self.events.get(key)
        if event:
            btn.configure(text=event["title"], bg=CATEGORY_COLOURS[event["category"]], fg="white")
        else:
            btn.configure(text="", bg=PANEL, fg=INK)
 
    def open_cell(self, day, hour):
        key = f"{day}-{hour}"
        existing = self.events.get(key)
 
        dialog = tk.Toplevel(self)
        dialog.title(f"{day} - {format_hour(hour)}")
        dialog.configure(bg=PANEL)
        dialog.transient(self)
        dialog.grab_set()
        dialog.resizable(False, False)
 
        ttk.Label(dialog, text="What's happening", font=FONT_MONO, background=PANEL, foreground=INK_SOFT).pack(
            anchor="w", padx=14, pady=(14, 4)
        )
        title_var = tk.StringVar(value=existing["title"] if existing else "")
        title_entry = ttk.Entry(dialog, textvariable=title_var, font=FONT_UI, width=28)
        title_entry.pack(padx=14, pady=(0, 10))
        title_entry.focus_set()
 
        ttk.Label(dialog, text="Category", font=FONT_MONO, background=PANEL, foreground=INK_SOFT).pack(
            anchor="w", padx=14
        )
        category_var = tk.StringVar(value=existing["category"] if existing else CATEGORY_NAMES[0])
        cat_combo = ttk.Combobox(
            dialog, textvariable=category_var, values=CATEGORY_NAMES, state="readonly", font=FONT_UI
        )
        cat_combo.pack(padx=14, pady=(0, 14), fill="x")
 
        button_row = ttk.Frame(dialog, style="Panel.TFrame")
        button_row.pack(fill="x", padx=14, pady=(0, 14))
 
        def save():
            title = title_var.get().strip()
            if title:
                self.events[key] = {"title": title, "category": category_var.get()}
            elif key in self.events:
                del self.events[key]
            self.refresh_cell(day, hour)
            dialog.destroy()
 
        def remove():
            if key in self.events:
                del self.events[key]
            self.refresh_cell(day, hour)
            dialog.destroy()
 
        if existing:
            ttk.Button(button_row, text="Remove", command=remove).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(button_row, text="Save", command=save).pack(side="left", expand=True, fill="x", padx=(4, 0))
 
        dialog.bind("<Return>", lambda _e: save())
        dialog.bind("<Escape>", lambda _e: dialog.destroy())
 
 
# ------------------------------------------------------------------ #
# Meet tab — schedule and keep details for meetings
# ------------------------------------------------------------------ #
 
class MeetTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.meetings = app.data["meetings"]
        self.current_index = None
 
        self.configure(style="Paper.TFrame")
 
        # ---- left: meeting list ----
        left = ttk.Frame(self, style="Panel.TFrame", width=240)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
 
        ttk.Button(left, text="+ New meeting", command=self.new_meeting).pack(
            fill="x", padx=10, pady=10
        )
 
        self.meeting_listbox = tk.Listbox(
            left,
            font=FONT_UI,
            bg=PANEL,
            fg=INK,
            highlightthickness=0,
            relief="flat",
            selectbackground=ACCENT_SOFT,
            selectforeground=INK,
        )
        self.meeting_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.meeting_listbox.bind("<<ListboxSelect>>", self.on_select_meeting)
 
        ttk.Button(left, text="Delete meeting", command=self.delete_meeting).pack(
            fill="x", padx=10, pady=(0, 10)
        )
 
        # ---- right: details form ----
        right = ttk.Frame(self, style="Paper.TFrame")
        right.pack(side="left", fill="both", expand=True, padx=16, pady=16)
 
        ttk.Label(right, text="Meeting", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", pady=(0, 10)
        )
 
        self.title_var = tk.StringVar()
        self.date_var = tk.StringVar()
        self.time_var = tk.StringVar()
        self.link_var = tk.StringVar()
        self.attendees_var = tk.StringVar()
 
        self._field(right, "Title", self.title_var)
        date_row = ttk.Frame(right, style="Paper.TFrame")
        date_row.pack(fill="x", pady=4)
        ttk.Label(date_row, text="Date (YYYY-MM-DD)", width=18, foreground=INK_SOFT).pack(side="left")
        ttk.Entry(date_row, textvariable=self.date_var, font=FONT_UI).pack(side="left", fill="x", expand=True)
 
        time_row = ttk.Frame(right, style="Paper.TFrame")
        time_row.pack(fill="x", pady=4)
        ttk.Label(time_row, text="Time", width=18, foreground=INK_SOFT).pack(side="left")
        ttk.Entry(time_row, textvariable=self.time_var, font=FONT_UI).pack(side="left", fill="x", expand=True)
 
        self._field(right, "Video link / location", self.link_var)
 
        video_row = ttk.Frame(right, style="Paper.TFrame")
        video_row.pack(fill="x", pady=(0, 4))
        ttk.Button(video_row, text="Start / join video call", command=self.join_video_call).pack(
            side="left", expand=True, fill="x", padx=(0, 4)
        )
        ttk.Button(video_row, text="New video link", command=self.new_video_link).pack(
            side="left", expand=True, fill="x", padx=(4, 4)
        )
        ttk.Button(video_row, text="Copy link", command=self.copy_link).pack(
            side="left", expand=True, fill="x", padx=(4, 0)
        )
 
        self._field(right, "Attendees", self.attendees_var)
 
        ttk.Label(right, text="Notes", foreground=INK_SOFT).pack(anchor="w", pady=(8, 2))
        self.notes_text = tk.Text(right, font=FONT_BODY, height=8, wrap="word", bg=PANEL, fg=INK, relief="flat", padx=8, pady=8)
        self.notes_text.pack(fill="both", expand=True)
 
        ttk.Button(right, text="Save meeting", command=self.save_meeting).pack(fill="x", pady=(10, 0))
 
        self.refresh_meeting_list()
        if self.meetings:
            self.meeting_listbox.selection_set(0)
            self.load_meeting(0)
        else:
            self.set_form_state("disabled")
 
    def join_video_call(self):
        self.save_current_meeting()
        link = self.link_var.get().strip()
        if not link:
            link = generate_meet_link(self.title_var.get())
            self.link_var.set(link)
            self.save_current_meeting()
        if not (link.startswith("http://") or link.startswith("https://")):
            messagebox.showinfo(
                "Video call",
                "This meeting's link/location doesn't look like a web address, "
                "so it won't be opened as a video call:\n\n" + link,
            )
            return
        webbrowser.open(link)
 
    def new_video_link(self):
        self.link_var.set(generate_meet_link(self.title_var.get()))
        self.save_current_meeting()
 
    def copy_link(self):
        link = self.link_var.get().strip()
        if not link:
            messagebox.showinfo("Copy link", "There's no link to copy yet.")
            return
        self.clipboard_clear()
        self.clipboard_append(link)
        messagebox.showinfo("Copy link", "Video call link copied to clipboard.")
 
    def _field(self, parent, label, var):
        row = ttk.Frame(parent, style="Paper.TFrame")
        row.pack(fill="x", pady=4)
        ttk.Label(row, text=label, width=18, foreground=INK_SOFT).pack(side="left")
        ttk.Entry(row, textvariable=var, font=FONT_UI).pack(side="left", fill="x", expand=True)
 
    def set_form_state(self, state):
        # enable/disable isn't critical for ttk.Entry bound to StringVars; kept simple
        pass
 
    def refresh_meeting_list(self):
        self.meeting_listbox.delete(0, "end")
        for m in self.meetings:
            label = f"{m['title']}  —  {m['date']} {m['time']}".strip()
            self.meeting_listbox.insert("end", label)
 
    def on_select_meeting(self, _event):
        selection = self.meeting_listbox.curselection()
        if not selection:
            return
        self.save_current_meeting()
        self.load_meeting(selection[0])
 
    def load_meeting(self, index):
        self.current_index = index
        m = self.meetings[index]
        self.title_var.set(m.get("title", ""))
        self.date_var.set(m.get("date", ""))
        self.time_var.set(m.get("time", ""))
        self.link_var.set(m.get("link", ""))
        self.attendees_var.set(m.get("attendees", ""))
        self.notes_text.delete("1.0", "end")
        self.notes_text.insert("1.0", m.get("notes", ""))
 
    def save_current_meeting(self):
        if self.current_index is None:
            return
        m = self.meetings[self.current_index]
        m["title"] = self.title_var.get()
        m["date"] = self.date_var.get()
        m["time"] = self.time_var.get()
        m["link"] = self.link_var.get()
        m["attendees"] = self.attendees_var.get()
        m["notes"] = self.notes_text.get("1.0", "end-1c")
 
    def save_meeting(self):
        self.save_current_meeting()
        self.refresh_meeting_list()
        if self.current_index is not None:
            self.meeting_listbox.selection_set(self.current_index)
        messagebox.showinfo("Saved", "Meeting saved.")
 
    def new_meeting(self):
        self.save_current_meeting()
        today = datetime.date.today().isoformat()
        meeting = {
            "id": self.app.data["next_meeting_id"],
            "title": "New meeting",
            "date": today,
            "time": "10:00 AM",
            "link": generate_meet_link("new-meeting"),
            "attendees": "",
            "notes": "",
        }
        self.app.data["next_meeting_id"] += 1
        self.meetings.insert(0, meeting)
        self.refresh_meeting_list()
        self.meeting_listbox.selection_clear(0, "end")
        self.meeting_listbox.selection_set(0)
        self.load_meeting(0)
 
    def delete_meeting(self):
        if self.current_index is None:
            return
        if not messagebox.askyesno("Delete meeting", "Delete this meeting?"):
            return
        del self.meetings[self.current_index]
        self.current_index = None
        self.refresh_meeting_list()
        if self.meetings:
            self.meeting_listbox.selection_set(0)
            self.load_meeting(0)
        else:
            self.title_var.set("")
            self.date_var.set("")
            self.time_var.set("")
            self.link_var.set("")
            self.attendees_var.set("")
            self.notes_text.delete("1.0", "end")
 
 
# ------------------------------------------------------------------ #
# Publish tab — share notes as read-only "published" works
# ------------------------------------------------------------------ #
 
class PublishTab(ttk.Frame):
    TYPE_LABELS = {"article": "Note", "book": "Book", "message": "Message"}
 
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.published = app.data["published"]
        self.current_index = None
 
        self.configure(style="Paper.TFrame")
 
        # ---- left: list of published works ----
        left = ttk.Frame(self, style="Panel.TFrame", width=240)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
 
        ttk.Button(left, text="Publish...", command=self.open_publish_dialog).pack(
            fill="x", padx=10, pady=10
        )
 
        self.published_listbox = tk.Listbox(
            left,
            font=FONT_UI,
            bg=PANEL,
            fg=INK,
            highlightthickness=0,
            relief="flat",
            selectbackground=ACCENT_SOFT,
            selectforeground=INK,
        )
        self.published_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.published_listbox.bind("<<ListboxSelect>>", self.on_select_published)
 
        ttk.Button(left, text="Unpublish", command=self.unpublish).pack(fill="x", padx=10, pady=(0, 10))
 
        # ---- right: viewer ----
        right = ttk.Frame(self, style="Paper.TFrame")
        right.pack(side="left", fill="both", expand=True, padx=16, pady=16)
 
        self.heading_var = tk.StringVar(value="Nothing published yet")
        ttk.Label(right, textvariable=self.heading_var, font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w"
        )
 
        self.byline_var = tk.StringVar(value="")
        ttk.Label(right, textvariable=self.byline_var, font=FONT_MONO, background=PAPER, foreground=INK_SOFT).pack(
            anchor="w", pady=(2, 12)
        )
 
        viewer_frame = ttk.Frame(right, style="Panel.TFrame")
        viewer_frame.pack(fill="both", expand=True)
        self.viewer = tk.Text(
            viewer_frame, font=FONT_BODY, wrap="word", bg=PANEL, fg=INK, relief="flat", padx=12, pady=12
        )
        self.viewer.pack(fill="both", expand=True)
        self.viewer.configure(state="disabled")
 
        self.refresh_published_list()
        if self.published:
            self.published_listbox.selection_set(0)
            self.show_published(0)
 
    def refresh_published_list(self):
        self.published_listbox.delete(0, "end")
        for p in self.published:
            label = self.TYPE_LABELS.get(p.get("type", "article"), "Note")
            self.published_listbox.insert("end", f"[{label}] {p['title']}  —  {p['author']}")
 
    def on_select_published(self, _event):
        selection = self.published_listbox.curselection()
        if not selection:
            return
        self.show_published(selection[0])
 
    def show_published(self, index):
        self.current_index = index
        p = self.published[index]
        label = self.TYPE_LABELS.get(p.get("type", "article"), "Note")
        self.heading_var.set(p["title"])
        self.byline_var.set(f"{label}  ·  by {p['author']}  ·  published {p['date']}")
        self.viewer.configure(state="normal")
        self.viewer.delete("1.0", "end")
        if p.get("type") == "book" and p.get("chapters"):
            parts = []
            for i, chapter in enumerate(p["chapters"], start=1):
                heading = f"Chapter {i}: {chapter['title']}"
                parts.append(heading + "\n" + "-" * len(heading) + "\n\n" + chapter["content"])
            self.viewer.insert("1.0", "\n\n\n".join(parts))
        else:
            self.viewer.insert("1.0", p["content"])
        self.viewer.configure(state="disabled")
 
    def unpublish(self):
        if self.current_index is None:
            return
        if not messagebox.askyesno("Unpublish", "Remove this work from Published?"):
            return
        del self.published[self.current_index]
        self.current_index = None
        self.refresh_published_list()
        if self.published:
            self.published_listbox.selection_set(0)
            self.show_published(0)
        else:
            self.heading_var.set("Nothing published yet")
            self.byline_var.set("")
            self.viewer.configure(state="normal")
            self.viewer.delete("1.0", "end")
            self.viewer.configure(state="disabled")
 
    def open_publish_dialog(self):
        notes = self.app.notes_tab.notes
        self.app.notes_tab.save_current_note()
        titles = [n["title"].strip() or "Untitled note" for n in notes]
 
        dialog = tk.Toplevel(self)
        dialog.title("Publish")
        dialog.configure(bg=PANEL)
        dialog.transient(self)
        dialog.grab_set()
        dialog.resizable(False, False)
 
        ttk.Label(dialog, text="What are you publishing?", font=FONT_MONO, background=PANEL, foreground=INK_SOFT).pack(
            anchor="w", padx=14, pady=(14, 4)
        )
        type_var = tk.StringVar(value="Article")
        type_combo = ttk.Combobox(
            dialog, textvariable=type_var, values=["Article", "Book", "Message"], state="readonly", font=FONT_UI
        )
        type_combo.pack(padx=14, fill="x")
 
        container = ttk.Frame(dialog, style="Panel.TFrame")
        container.pack(fill="both", expand=True, padx=14, pady=(10, 0))
 
        # ---- Article: publish one existing note as-is ----
        article_frame = ttk.Frame(container, style="Panel.TFrame")
        article_note_var = tk.StringVar(value=titles[0] if titles else "")
        if titles:
            ttk.Label(article_frame, text="Note", foreground=INK_SOFT).pack(anchor="w")
            ttk.Combobox(
                article_frame, textvariable=article_note_var, values=titles, state="readonly", font=FONT_UI
            ).pack(fill="x", pady=(0, 8))
        else:
            ttk.Label(article_frame, text="You don't have any notes yet.", foreground=INK_SOFT).pack(anchor="w")
 
        # ---- Book: combine several notes into chapters ----
        book_frame = ttk.Frame(container, style="Panel.TFrame")
        book_title_var = tk.StringVar(value="Untitled book")
        ttk.Label(book_frame, text="Book title", foreground=INK_SOFT).pack(anchor="w")
        ttk.Entry(book_frame, textvariable=book_title_var, font=FONT_UI).pack(fill="x", pady=(0, 8))
        ttk.Label(book_frame, text="Chapters — select notes in reading order", foreground=INK_SOFT).pack(anchor="w")
        chapters_listbox = tk.Listbox(
            book_frame,
            selectmode="extended",
            font=FONT_UI,
            height=6,
            bg=PANEL,
            fg=INK,
            highlightthickness=0,
            relief="flat",
            selectbackground=ACCENT_SOFT,
            selectforeground=INK,
        )
        for t in titles:
            chapters_listbox.insert("end", t)
        chapters_listbox.pack(fill="x", pady=(0, 4))
        ttk.Label(
            book_frame,
            text="Tip: ctrl/shift-click to pick multiple notes; they'll appear in the order shown here.",
            font=FONT_MONO,
            foreground=INK_SOFT,
            wraplength=300,
        ).pack(anchor="w")
 
        # ---- Message: write a short post directly ----
        message_frame = ttk.Frame(container, style="Panel.TFrame")
        message_title_var = tk.StringVar(value="")
        ttk.Label(message_frame, text="Title (optional)", foreground=INK_SOFT).pack(anchor="w")
        ttk.Entry(message_frame, textvariable=message_title_var, font=FONT_UI).pack(fill="x", pady=(0, 8))
        ttk.Label(message_frame, text="Message", foreground=INK_SOFT).pack(anchor="w")
        message_text = tk.Text(
            message_frame, font=FONT_BODY, height=6, wrap="word", bg=PANEL, fg=INK, relief="flat", padx=8, pady=8
        )
        message_text.pack(fill="both", expand=True)
 
        frames = {"Article": article_frame, "Book": book_frame, "Message": message_frame}
 
        def show_frame(*_args):
            for frame in frames.values():
                frame.pack_forget()
            frames[type_var.get()].pack(fill="both", expand=True)
 
        type_combo.bind("<<ComboboxSelected>>", show_frame)
        show_frame()
 
        ttk.Label(dialog, text="Published as", font=FONT_MONO, background=PANEL, foreground=INK_SOFT).pack(
            anchor="w", padx=14, pady=(10, 4)
        )
        author_var = tk.StringVar(value="You")
        ttk.Entry(dialog, textvariable=author_var, font=FONT_UI).pack(padx=14, fill="x", pady=(0, 14))
 
        def publish():
            kind = type_var.get()
 
            if kind == "Article":
                if not titles:
                    messagebox.showinfo("Publish", "Write a note first, then publish it here.")
                    return
                idx = titles.index(article_note_var.get())
                note = notes[idx]
                entry = {
                    "id": self.app.data["next_publish_id"],
                    "type": "article",
                    "title": note["title"].strip() or "Untitled note",
                    "author": author_var.get().strip() or "You",
                    "date": datetime.date.today().isoformat(),
                    "content": note["content"],
                    "chapters": [],
                }
 
            elif kind == "Book":
                selected = chapters_listbox.curselection()
                if not selected:
                    messagebox.showinfo("Publish", "Select at least one note to use as a chapter.")
                    return
                chapters = [
                    {"title": notes[i]["title"].strip() or "Untitled note", "content": notes[i]["content"]}
                    for i in selected
                ]
                entry = {
                    "id": self.app.data["next_publish_id"],
                    "type": "book",
                    "title": book_title_var.get().strip() or "Untitled book",
                    "author": author_var.get().strip() or "You",
                    "date": datetime.date.today().isoformat(),
                    "content": "",
                    "chapters": chapters,
                }
 
            else:  # Message
                content = message_text.get("1.0", "end-1c").strip()
                if not content:
                    messagebox.showinfo("Publish", "Write a message first.")
                    return
                entry = {
                    "id": self.app.data["next_publish_id"],
                    "type": "message",
                    "title": message_title_var.get().strip() or "Untitled message",
                    "author": author_var.get().strip() or "You",
                    "date": datetime.date.today().isoformat(),
                    "content": content,
                    "chapters": [],
                }
 
            self.app.data["next_publish_id"] += 1
            self.published.insert(0, entry)
            self.refresh_published_list()
            self.published_listbox.selection_clear(0, "end")
            self.published_listbox.selection_set(0)
            self.show_published(0)
            dialog.destroy()
 
        button_row = ttk.Frame(dialog, style="Panel.TFrame")
        button_row.pack(fill="x", padx=14, pady=(0, 14))
        ttk.Button(button_row, text="Cancel", command=dialog.destroy).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(button_row, text="Publish", command=publish).pack(side="left", expand=True, fill="x", padx=(4, 0))
 
 
# ------------------------------------------------------------------ #
# Stickers tab — a sticker palette for notes
# ------------------------------------------------------------------ #
 
class StickersTab(ttk.Frame):
    STICKERS = [
        ("Smileys", ["😀", "😃", "😄", "😁", "😆", "😂", "🥰", "😍", "🤩", "😎"]),
        ("Animals", ["🐶", "🐱", "🦊", "🐻", "🐼", "🐨", "🐯", "🦁", "🐸", "🐵"]),
        ("Nature", ["🌸", "🌼", "🌻", "🌲", "🌳", "🌴", "🌵", "🍀", "🍁", "🌈"]),
        ("Food", ["🍎", "🍌", "🍓", "🍕", "🍔", "🍟", "🍰", "🍦", "🍩", "☕"]),
        ("Symbols", ["❤️", "✨", "🌟", "🎉", "🎈", "🔥", "💡", "🎵", "🎯", "✅"]),
    ]
 
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")
 
        ttk.Label(self, text="Stickers", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        ttk.Label(
            self,
            text="Click a sticker to insert it into the current note, or copy it to the clipboard.",
            font=FONT_UI,
            background=PAPER,
            foreground=INK_SOFT,
        ).pack(anchor="w", padx=16, pady=(0, 10))
 
        self.current_sticker = ""
        self.selected_sticker_var = tk.StringVar(value="No sticker selected")
        ttk.Label(self, textvariable=self.selected_sticker_var, font=FONT_MONO, background=PAPER, foreground=INK_SOFT).pack(
            anchor="w", padx=16, pady=(0, 6)
        )
 
        palette = ttk.Frame(self, style="Paper.TFrame")
        palette.pack(fill="both", expand=True, padx=16, pady=(0, 16))
 
        for category, stickers in self.STICKERS:
            section = ttk.LabelFrame(palette, text=category, labelanchor="n", style="Panel.TFrame")
            section.pack(fill="x", pady=(0, 12))
            button_row = ttk.Frame(section, style="Paper.TFrame")
            button_row.pack(fill="x", padx=8, pady=8)
            for sticker in stickers:
                btn = tk.Button(
                    button_row,
                    text=sticker,
                    font=("Segoe UI Emoji", 16),
                    width=3,
                    relief="flat",
                    bg=PANEL,
                    fg=INK,
                    command=lambda s=sticker: self.select_sticker(s),
                )
                btn.pack(side="left", padx=2, pady=2)
 
        controls = ttk.Frame(self, style="Paper.TFrame")
        controls.pack(fill="x", padx=16, pady=(0, 16))
        ttk.Button(controls, text="Insert into note", command=self.insert_into_note).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Copy sticker", command=self.copy_sticker).pack(side="left")
 
    def select_sticker(self, sticker):
        self.current_sticker = sticker
        self.selected_sticker_var.set(f"Selected: {sticker}")
 
    def insert_into_note(self):
        if not self.current_sticker:
            messagebox.showinfo("Stickers", "Select a sticker first.")
            return
        note_tab = getattr(self.app, "notes_tab", None)
        if note_tab is None:
            messagebox.showinfo("Stickers", "Notes tab is not available.")
            return
        note_tab.text.insert("insert", self.current_sticker)
        note_tab.save_current_note()
        note_tab.check_grammar()
 
    def copy_sticker(self):
        if not self.current_sticker:
            messagebox.showinfo("Stickers", "Select a sticker first.")
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_sticker)
        messagebox.showinfo("Stickers", "Sticker copied to clipboard.")


# ------------------------------------------------------------------ #
# Chat tab — simple peer-to-peer chat UI (local only)
# ------------------------------------------------------------------ #

class ChatTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")

        ttk.Label(self, text="Chat", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        ttk.Label(
            self,
            text="Create or join chat rooms and exchange messages. Messages are saved locally.",
            font=FONT_UI,
            background=PAPER,
            foreground=INK_SOFT,
        ).pack(anchor="w", padx=16, pady=(0, 10))

        main = ttk.Frame(self, style="Paper.TFrame")
        main.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # left: room list and controls
        left = ttk.Frame(main, style="Panel.TFrame", width=180)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        ttk.Button(left, text="+ New room", command=self.create_room).pack(fill="x", padx=8, pady=8)
        self.room_listbox = tk.Listbox(
            left,
            font=FONT_UI,
            bg=PANEL,
            fg=INK,
            highlightthickness=0,
            relief="flat",
            selectbackground=ACCENT_SOFT,
            selectforeground=INK,
        )
        self.room_listbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.room_listbox.bind("<<ListboxSelect>>", lambda e: self.on_select_room())
        ttk.Button(left, text="Delete room", command=self.delete_room).pack(fill="x", padx=8, pady=(0, 8))

        # right: chat messages
        right = ttk.Frame(main, style="Paper.TFrame")
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.chat_box = tk.Text(right, font=FONT_BODY, wrap="word", bg=PANEL, fg=INK, state="disabled", relief="flat", padx=8, pady=8)
        self.chat_box.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(right, command=self.chat_box.yview)
        scrollbar.pack(side="right", fill="y")
        self.chat_box.configure(yscrollcommand=scrollbar.set)

        input_row = ttk.Frame(self, style="Paper.TFrame")
        input_row.pack(fill="x", padx=16, pady=(0, 12))
        self.msg_var = tk.StringVar()
        entry = ttk.Entry(input_row, textvariable=self.msg_var, font=FONT_UI)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda e: self.send_message())
        ttk.Button(input_row, text="Send", command=self.send_message).pack(side="left")

        # ensure data structure
        self.app.data.setdefault("chat_rooms", {})
        # populate rooms
        self.current_room = None
        self.populate_rooms()
        # select first room
        if self.room_listbox.size() > 0:
            self.room_listbox.selection_set(0)
            self.on_select_room()

    def populate_rooms(self):
        self.room_listbox.delete(0, "end")
        for name in sorted(self.app.data.get("chat_rooms", {}).keys()):
            self.room_listbox.insert("end", name)

    def on_select_room(self):
        sel = self.room_listbox.curselection()
        if not sel:
            return
        name = self.room_listbox.get(sel[0])
        self.current_room = name
        self.load_messages(name)

    def load_messages(self, room):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        msgs = self.app.data.get("chat_rooms", {}).get(room, [])
        for m in msgs:
            if isinstance(m, dict):
                ts = m.get("ts")
                who = m.get("who", "")
                text = m.get("text", "")
            else:
                ts = None
                who = ""
                text = str(m)
            if ts:
                try:
                    t = datetime.datetime.fromisoformat(ts)
                    timestr = t.strftime("%H:%M")
                except Exception:
                    timestr = ts
                self.chat_box.insert("end", f"[{timestr}] {who}: {text}\n")
            else:
                self.chat_box.insert("end", f"{who}: {text}\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def create_room(self):
        name = simpledialog.askstring("New room", "Room name:", parent=self)
        if not name:
            return
        name = name.strip()
        if not name:
            return
        rooms = self.app.data.setdefault("chat_rooms", {})
        if name in rooms:
            messagebox.showinfo("Chat", "A room with that name already exists.")
            return
        rooms[name] = []
        save_data(self.app.data)
        self.populate_rooms()
        # select new room
        idx = list(sorted(rooms.keys())).index(name)
        self.room_listbox.selection_clear(0, "end")
        self.room_listbox.selection_set(idx)
        self.on_select_room()

    def delete_room(self):
        sel = self.room_listbox.curselection()
        if not sel:
            return
        name = self.room_listbox.get(sel[0])
        rooms = self.app.data.get("chat_rooms", {})
        if len(rooms) <= 1:
            messagebox.showinfo("Chat", "Cannot delete the last room.")
            return
        if not messagebox.askyesno("Delete room", f"Delete room '{name}'? This will remove its messages."):
            return
        rooms.pop(name, None)
        save_data(self.app.data)
        self.populate_rooms()
        # select first room
        if self.room_listbox.size() > 0:
            self.room_listbox.selection_set(0)
            self.on_select_room()

    def send_message(self):
        text = self.msg_var.get().strip()
        if not text or not self.current_room:
            return
        msg = {"who": "You", "text": text, "ts": datetime.datetime.now().isoformat()}
        rooms = self.app.data.setdefault("chat_rooms", {})
        rooms.setdefault(self.current_room, []).append(msg)
        save_data(self.app.data)
        # append to view
        try:
            timestr = datetime.datetime.fromisoformat(msg["ts"]).strftime("%H:%M")
        except Exception:
            timestr = msg["ts"]
        self._append_message(f"[{timestr}] {msg['who']}", msg["text"])
        self.msg_var.set("")

    def _append_message(self, who, text):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"{who}: {text}\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")
 
 
# ------------------------------------------------------------------ #
# Assistant tab — a small rule-based helper for the app
# ------------------------------------------------------------------ #
 
class AssistantTab(ttk.Frame):
    HELP_TEXT = (
        "Here's what I can help with:\n"
        "  • new note <title>           — create a note\n"
        "  • list notes                 — show all note titles\n"
        "  • word count                 — count words in the open note\n"
        "  • check grammar              — check the open note for issues\n"
        "  • check grammar: <text>      — check a piece of text\n"
        "  • today / schedule           — show today's plan\n"
        "  • list meetings              — show upcoming meetings\n"
        "  • join <meeting title>       — open that meeting's video call\n"
        "  • list published             — show published books, notes & messages\n"
        "  • help                       — show this message again"
    )
 
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
 
        self.configure(style="Paper.TFrame")
 
        ttk.Label(self, text="Assistant", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        ttk.Label(
            self,
            text="A small offline helper for your notes, schedule, and writing.",
            font=FONT_UI,
            background=PAPER,
            foreground=INK_SOFT,
        ).pack(anchor="w", padx=16, pady=(0, 10))
 
        chat_frame = ttk.Frame(self, style="Panel.TFrame")
        chat_frame.pack(fill="both", expand=True, padx=16)
 
        self.chat = tk.Text(
            chat_frame, font=FONT_BODY, wrap="word", bg=PANEL, fg=INK, relief="flat", padx=12, pady=12, state="disabled"
        )
        self.chat.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(chat_frame, command=self.chat.yview)
        scrollbar.pack(side="right", fill="y")
        self.chat.configure(yscrollcommand=scrollbar.set)
 
        self.chat.tag_configure("user", foreground=ACCENT, font=FONT_UI_BOLD)
        self.chat.tag_configure("assistant", foreground=RED, font=FONT_UI_BOLD)
        self.chat.tag_configure("body", foreground=INK, font=FONT_BODY)
 
        input_row = ttk.Frame(self, style="Paper.TFrame")
        input_row.pack(fill="x", padx=16, pady=12)
 
        self.input_var = tk.StringVar()
        entry = ttk.Entry(input_row, textvariable=self.input_var, font=FONT_UI)
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<Return>", lambda _e: self.send())
        entry.focus_set()
 
        ttk.Button(input_row, text="Send", command=self.send).pack(side="left", padx=(8, 0))
 
        self.append("assistant", "Hi! I'm your Aerii assistant. Type \"help\" to see what I can do.")
 
    def append(self, who, text):
        self.chat.configure(state="normal")
        label = "You" if who == "user" else "Assistant"
        self.chat.insert("end", f"{label}: ", who)
        self.chat.insert("end", text + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see("end")
 
    def send(self):
        message = self.input_var.get().strip()
        if not message:
            return
        self.input_var.set("")
        self.append("user", message)
        reply = self.respond(message)
        self.append("assistant", reply)
 
    def respond(self, message):
        lower = message.lower().strip()
 
        if lower in ("help", "?", "commands"):
            return self.HELP_TEXT
 
        if lower in ("hi", "hello", "hey"):
            return "Hello! Type \"help\" any time to see what I can do."
 
        if lower.startswith("new note"):
            title = message[len("new note"):].strip(" :-")
            self.app.notes_tab.new_note()
            if title:
                self.app.notes_tab.title_var.set(title)
                self.app.notes_tab.on_title_change(None)
            return f"Created a new note{' called ' + title if title else ''}. Switch to the Notes tab to start writing."
 
        if lower in ("list notes", "notes"):
            notes = self.app.notes_tab.notes
            if not notes:
                return "You don't have any notes yet."
            lines = [f"  • {n['title'].strip() or 'Untitled note'}" for n in notes]
            return "Your notes:\n" + "\n".join(lines)
 
        if lower == "word count":
            self.app.notes_tab.save_current_note()
            content = self.app.notes_tab.text.get("1.0", "end-1c")
            words = len(content.split())
            return f"The open note has {words} word{'s' if words != 1 else ''}."
 
        if lower.startswith("check grammar"):
            remainder = message[len("check grammar"):].strip(" :")
            if remainder:
                text = remainder
            else:
                self.app.notes_tab.save_current_note()
                text = self.app.notes_tab.text.get("1.0", "end-1c")
            issues = find_issues(text)
            if not issues:
                return "Looks clean to me — no issues found."
            lines = [f"  • [{i['type']}] {i['original']!r} -> {i['suggestion']!r}" for i in issues[:10]]
            extra = "" if len(issues) <= 10 else f"\n  ...and {len(issues) - 10} more"
            return f"I found {len(issues)} issue(s):\n" + "\n".join(lines) + extra
 
        if lower in ("today", "schedule", "today's schedule"):
            weekday_index = datetime.date.today().weekday()  # Monday = 0
            day = WEEKDAYS[weekday_index]
            events = self.app.timetable_tab.events
            todays = [
                (h, events[f"{day}-{h}"])
                for h in HOURS
                if f"{day}-{h}" in events
            ]
            if not todays:
                return f"Nothing on the timetable for {day}. Looks like a free day!"
            lines = [f"  • {format_hour(h)} — {ev['title']} ({ev['category']})" for h, ev in todays]
            return f"Today's plan ({day}):\n" + "\n".join(lines)
 
        if lower in ("list meetings", "meetings"):
            meetings = self.app.meet_tab.meetings
            if not meetings:
                return "You don't have any meetings scheduled."
            lines = [f"  • {m['title']} — {m['date']} {m['time']}" for m in meetings]
            return "Your meetings:\n" + "\n".join(lines)
 
        if lower.startswith("join "):
            name = message[len("join "):].strip()
            meetings = self.app.meet_tab.meetings
            for m in meetings:
                if m["title"].strip().lower() == name.lower():
                    link = m.get("link", "").strip()
                    if not link:
                        link = generate_meet_link(m["title"])
                        m["link"] = link
                    if not (link.startswith("http://") or link.startswith("https://")):
                        return (
                            f"\"{m['title']}\"'s location isn't a web link, so I can't "
                            f"open it as a video call: {link}"
                        )
                    webbrowser.open(link)
                    return f"Opening the video call for \"{m['title']}\"..."
            return f"I couldn't find a meeting called \"{name}\". Try \"list meetings\"."
 
        if lower in ("list published", "published"):
            published = self.app.publish_tab.published
            if not published:
                return "Nothing has been published yet."
            lines = [
                f"  • [{PublishTab.TYPE_LABELS.get(p.get('type', 'article'), 'Note')}] "
                f"{p['title']} by {p['author']} ({p['date']})"
                for p in published
            ]
            return "Published works:\n" + "\n".join(lines)
 
        return (
            "I'm not sure how to help with that yet. "
            'Type "help" to see the things I can do.'
        )
 
 
 
 # ------------------------------------------------------------------ #
# Appearance / settings tab — let the user customize the look
# ------------------------------------------------------------------ #
 
class SettingsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")
 
        settings = app.data["settings"]
 
        ttk.Label(self, text="Appearance", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        ttk.Label(
            self,
            text="Pick a theme, colors, and fonts to make Aerii feel like yours.",
            font=FONT_UI,
            background=PAPER,
            foreground=INK_SOFT,
        ).pack(anchor="w", padx=16, pady=(0, 14))
 
        body = ttk.Frame(self, style="Paper.TFrame")
        body.pack(fill="both", expand=True, padx=16)
 
        # ---- theme presets ----
        ttk.Label(body, text="Theme", font=FONT_UI_BOLD, background=PAPER, foreground=INK).pack(
            anchor="w", pady=(0, 6)
        )
        self.theme_var = tk.StringVar(value=settings.get("theme_name", "Paper"))
        preset_row = ttk.Frame(body, style="Paper.TFrame")
        preset_row.pack(fill="x", pady=(0, 18))
        for name, colors in THEMES.items():
            self._theme_swatch(preset_row, name, colors)
        custom_frame = ttk.Frame(preset_row, style="Paper.TFrame")
        custom_frame.pack(side="left", padx=6)
        ttk.Radiobutton(custom_frame, text="Custom", variable=self.theme_var, value="Custom").pack(side="left")
 
        # ---- custom colors ----
        ttk.Label(body, text="Custom colors", font=FONT_UI_BOLD, background=PAPER, foreground=INK).pack(
            anchor="w", pady=(0, 6)
        )
        ttk.Label(
            body,
            text='Pick "Custom" above, then choose colors here. Applying will switch the theme to Custom.',
            font=FONT_MONO,
            background=PAPER,
            foreground=INK_SOFT,
            wraplength=560,
        ).pack(anchor="w", pady=(0, 6))
        self.custom_colors = dict(settings.get("custom_colors") or THEMES["Paper"])
        colors_row = ttk.Frame(body, style="Paper.TFrame")
        colors_row.pack(fill="x", pady=(0, 18))
        for key, label in [
            ("paper", "Background"),
            ("panel", "Panels"),
            ("ink", "Text"),
            ("accent", "Accent"),
            ("red", "Highlight"),
        ]:
            self._color_picker(colors_row, key, label)
 
        # ---- fonts ----
        ttk.Label(body, text="Fonts", font=FONT_UI_BOLD, background=PAPER, foreground=INK).pack(
            anchor="w", pady=(0, 6)
        )
        font_row = ttk.Frame(body, style="Paper.TFrame")
        font_row.pack(fill="x", pady=(0, 18))
 
        ttk.Label(font_row, text="Body font", foreground=INK_SOFT).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.body_font_var = tk.StringVar(value=settings.get("body_font", "Georgia"))
        ttk.Combobox(
            font_row, textvariable=self.body_font_var, values=FONT_CHOICES_BODY, state="readonly", width=20
        ).grid(row=0, column=1, padx=(0, 24), pady=4)
 
        ttk.Label(font_row, text="Interface font", foreground=INK_SOFT).grid(row=0, column=2, sticky="w", padx=(0, 8), pady=4)
        self.ui_font_var = tk.StringVar(value=settings.get("ui_font", "Segoe UI"))
        ttk.Combobox(
            font_row, textvariable=self.ui_font_var, values=FONT_CHOICES_UI, state="readonly", width=20
        ).grid(row=0, column=3, padx=(0, 24), pady=4)
 
        ttk.Label(font_row, text="Text size", foreground=INK_SOFT).grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.size_var = tk.IntVar(value=settings.get("base_size", 12))
        ttk.Spinbox(font_row, from_=10, to=20, textvariable=self.size_var, width=5).grid(
            row=1, column=1, sticky="w", pady=4
        )
 
        # ---- actions ----
        btn_row = ttk.Frame(body, style="Paper.TFrame")
        btn_row.pack(fill="x", pady=(8, 0))
        ttk.Button(btn_row, text="Apply", command=self.apply).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Reset to defaults", command=self.reset).pack(side="left")
 
    def _theme_swatch(self, parent, name, colors):
        frame = ttk.Frame(parent, style="Paper.TFrame")
        frame.pack(side="left", padx=6)
        ttk.Radiobutton(frame, text=name, variable=self.theme_var, value=name).pack(side="left")
        tk.Frame(frame, width=36, height=16, bg=colors["accent"], highlightthickness=1, highlightbackground=LINE).pack(
            side="left", padx=(4, 0)
        )
 
    def _color_picker(self, parent, key, label):
        frame = ttk.Frame(parent, style="Paper.TFrame")
        frame.pack(side="left", padx=(0, 16))
        ttk.Label(frame, text=label, foreground=INK_SOFT).pack(anchor="w")
        row = ttk.Frame(frame, style="Paper.TFrame")
        row.pack(anchor="w", pady=(2, 0))
        swatch = tk.Frame(row, width=24, height=20, bg=self.custom_colors.get(key, "#cccccc"), highlightthickness=1, highlightbackground=LINE)
        swatch.pack(side="left", padx=(0, 6))
 
        def pick():
            result = colorchooser.askcolor(color=self.custom_colors.get(key), title=f"Choose {label} color")
            if result and result[1]:
                self.custom_colors[key] = result[1]
                swatch.configure(bg=result[1])
                self.theme_var.set("Custom")
 
        ttk.Button(row, text="Choose...", command=pick).pack(side="left")
 
    def apply(self):
        settings = self.app.data["settings"]
        settings["theme_name"] = self.theme_var.get()
        settings["custom_colors"] = self.custom_colors
        settings["body_font"] = self.body_font_var.get()
        settings["ui_font"] = self.ui_font_var.get()
        try:
            settings["base_size"] = int(self.size_var.get())
        except (tk.TclError, ValueError):
            settings["base_size"] = DEFAULT_SETTINGS["base_size"]
        self.app.rebuild_ui()
 
    def reset(self):
        self.app.data["settings"] = dict(DEFAULT_SETTINGS)
        self.app.data["settings"]["custom_colors"] = dict(THEMES["Paper"])
        self.app.rebuild_ui()
 
# ------------------------------------------------------------------ #
# App
# ------------------------------------------------------------------ #
 
class AeriiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aerii")
        self.geometry("1000x650")
        self.configure(bg=PAPER)
 
        self.data = load_data()
        apply_theme_globals(self)
 
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Paper.TFrame", background=PAPER)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=PAPER, foreground=INK, font=FONT_UI)
        style.configure("TButton", font=FONT_UI, padding=6)
        style.configure("TEntry", font=FONT_UI)
        style.configure("TNotebook", background=PAPER, borderwidth=0)
        style.configure("TNotebook.Tab", font=FONT_UI_BOLD, padding=(14, 6))
 
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
 
        self.notes_tab = NotesTab(self.notebook, self)
        self.timetable_tab = TimetableTab(self.notebook, self)
        self.meet_tab = MeetTab(self.notebook, self)
        self.publish_tab = PublishTab(self.notebook, self)
        # instantiate ChatTab so the Chat tab appears
        self.chat_tab = ChatTab(self.notebook, self)
        self.settings_tab = SettingsTab(self.notebook, self)
        self.stickers_tab = StickersTab(self.notebook, self)
        self.assistant_tab = AssistantTab(self.notebook, self)
 
        self.notebook.add(self.notes_tab, text="Notes")
        self.notebook.add(self.timetable_tab, text="Week Plan")
        self.notebook.add(self.meet_tab, text="Meet")
        self.notebook.add(self.publish_tab, text="Publish")
        if self.chat_tab:
            self.notebook.add(self.chat_tab, text="Chat")
        self.notebook.add(self.settings_tab, text="Settings")
        self.notebook.add(self.stickers_tab, text="Stickers")
        self.notebook.add(self.assistant_tab, text="Assistant")
 
        self.protocol("WM_DELETE_WINDOW", self.on_close)
 
    def rebuild_ui(self):
        self.notes_tab.save_current_note()
        self.meet_tab.save_current_meeting()
        apply_theme_globals(self)
        self.configure(bg=PAPER)
 
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Paper.TFrame", background=PAPER)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=PAPER, foreground=INK, font=FONT_UI)
        style.configure("TButton", font=FONT_UI, padding=6)
        style.configure("TEntry", font=FONT_UI)
        style.configure("TNotebook", background=PAPER, borderwidth=0)
        style.configure("TNotebook.Tab", font=FONT_UI_BOLD, padding=(14, 6))
 
        current_tab = self.notebook.index("current") if self.notebook.index("end") > 0 else 0
        self.notebook.destroy()
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
 
        self.notes_tab = NotesTab(self.notebook, self)
        self.timetable_tab = TimetableTab(self.notebook, self)
        self.meet_tab = MeetTab(self.notebook, self)
        self.publish_tab = PublishTab(self.notebook, self)
        self.settings_tab = SettingsTab(self.notebook, self)
        self.stickers_tab = StickersTab(self.notebook, self)
        self.assistant_tab = AssistantTab(self.notebook, self)
 
        self.notebook.add(self.notes_tab, text="Notes")
        self.notebook.add(self.timetable_tab, text="Week Plan")
        self.notebook.add(self.meet_tab, text="Meet")
        self.notebook.add(self.publish_tab, text="Publish")
        self.notebook.add(self.settings_tab, text="Settings")
        self.notebook.add(self.stickers_tab, text="Stickers")
        self.notebook.add(self.assistant_tab, text="Assistant")
        self.notebook.select(min(current_tab, self.notebook.index("end") - 1))
 
    def on_close(self):
        self.notes_tab.save_current_note()
        save_data(self.data)
        self.destroy()
 
 
if __name__ == "__main__":
    app = AeriiApp()
    app.mainloop()