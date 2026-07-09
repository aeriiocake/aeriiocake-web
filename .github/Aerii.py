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
        dialog.transient(self) # type: ignore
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
    TYPE_LABELS = {"article": "Note", "book": "Book", "message": "Message", "photo": "Photo"}
 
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
        dialog.transient(self) # type: ignore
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
 
is_public = True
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
        ("Custom", ["add"])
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
            text="Click a sticker to insert it into the current note, the home screen, or copy it to the clipboard.",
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

is_available_as_an_extention= True

# ------------------------------------------------------------------ #
# Chat tab — with Specific Person Targeting
# ------------------------------------------------------------------ #

# ------------------------------------------------------------------ #
# Chat tab — with Specific Person Targeting
# ------------------------------------------------------------------ #

class ChatTab(ttk.Frame): # type: ignore
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")
        
        # Dictionary to store conversation histories separately for each person
        self.conversations = {
            "Alex (Design)": "",
            "Jordan (Dev)": "",
            "Sam (Manager)": ""
        }
        
        # --- Top Header with Person Selector ---
        top_bar = ttk.Frame(self, style="Panel.TFrame", height=45)
        top_bar.pack(fill="x", side="top")
        top_bar.pack_propagate(False)

        ttk.Label(
            top_bar, 
            text="Chat With:", 
            font=FONT_UI_BOLD, 
            foreground=INK, 
            background=PANEL
        ).pack(side="left", padx=(15, 5), pady=10)

        # Dropdown Menu to choose a specific person
        self.person_var = tk.StringVar(value="Alex (Design)")
        self.dropdown = ttk.Combobox(
            top_bar, 
            textvariable=self.person_var, 
            values=list(self.conversations.keys()), 
            state="readonly",
            width=15
        )
        self.dropdown.pack(side="left", padx=5, pady=10)
        self.dropdown.bind("<<ComboboxSelected>>", self.load_conversation)

        # --- Chat History View ---
        from tkinter import scrolledtext
        self.chat_history = scrolledtext.ScrolledText(
            self, 
            wrap="word", 
            bg=PANEL, 
            fg=INK, 
            font=FONT_BODY, 
            state="disabled", 
            bd=0, 
            highlightthickness=0
        )
        self.chat_history.pack(fill="both", expand=True, padx=16, pady=16)

        # --- Bottom Input Bar ---
        bottom_bar = ttk.Frame(self, style="Paper.TFrame")
        bottom_bar.pack(fill="x", side="bottom", padx=16, pady=(0, 16))

        self.msg_entry = ttk.Entry(bottom_bar, font=FONT_UI)
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.msg_entry.bind("<Return>", self.send_message)

        send_btn = ttk.Button(bottom_bar, text="Send", command=self.send_message)
        send_btn.pack(side="right")
        
        # Load the initial contact's history
        self.load_conversation()

    def load_conversation(self, event=None):
        """Loads the history of the selected person"""
        selected_person = self.person_var.get()
        history_text = self.conversations.get(selected_person, "")
        
        self.chat_history.config(state="normal")
        self.chat_history.delete("1.0", tk.END)
        self.chat_history.insert(tk.END, history_text)
        self.chat_history.config(state="disabled")
        self.chat_history.yview(tk.END)

    def send_message(self, event=None):
        message = self.msg_entry.get().strip()
        selected_person = self.person_var.get()
        
        if message:
            import datetime
            current_time = datetime.datetime.now().strftime("%H:%M")
            formatted_msg = f"You [{current_time}]:\n{message}\n\n"
            
            # Save message to this specific person's history log
            self.conversations[selected_person] += formatted_msg
            
            # Refresh view
            self.load_conversation()
            self.msg_entry.delete(0, "end")

            # ------------------------------------------------------------------ #
# Chat tab — with Add Dynamic Contacts Feature
# ------------------------------------------------------------------ #

class ChatTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")
        
        # Initial dictionary of people/contacts and their chat histories
        self.conversations = {
            "Alex (Design)": "",
            "Jordan (Dev)": "",
            "Sam (Manager)": ""
        }
        
        # --- Top Header with Person Selector & Add Button ---
        top_bar = ttk.Frame(self, style="Panel.TFrame", height=45)
        top_bar.pack(fill="x", side="top")
        top_bar.pack_propagate(False)

        ttk.Label(
            top_bar, 
            text="Chat With:", 
            font=FONT_UI_BOLD, 
            foreground=INK, 
            background=PANEL
        ).pack(side="left", padx=(15, 5), pady=10)

        # Dropdown Menu to choose a specific person
        self.person_var = tk.StringVar(value="Alex (Design)")
        self.dropdown = ttk.Combobox(
            top_bar, 
            textvariable=self.person_var, 
            values=list(self.conversations.keys()), 
            state="readonly",
            width=15
        )
        self.dropdown.pack(side="left", padx=5, pady=10)
        self.dropdown.bind("<<ComboboxSelected>>", self.load_conversation)

        # "Add Contact" Button
        add_contact_btn = ttk.Button(
            top_bar, 
            text="➕ Add Contact", 
            command=self.add_new_person
        )
        add_contact_btn.pack(side="left", padx=10, pady=10)

        # --- Chat History View ---
        from tkinter import scrolledtext
        self.chat_history = scrolledtext.ScrolledText(
            self, 
            wrap="word", 
            bg=PANEL, 
            fg=INK, 
            font=FONT_BODY, 
            state="disabled", 
            bd=0, 
            highlightthickness=0
        )
        self.chat_history.pack(fill="both", expand=True, padx=16, pady=16)

        # --- Bottom Input Bar ---
        bottom_bar = ttk.Frame(self, style="Paper.TFrame")
        bottom_bar.pack(fill="x", side="bottom", padx=16, pady=(0, 16))

        self.msg_entry = ttk.Entry(bottom_bar, font=FONT_UI)
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.msg_entry.bind("<Return>", self.send_message)

        send_btn = ttk.Button(bottom_bar, text="Send", command=self.send_message)
        send_btn.pack(side="right")
        
        # Load the initial contact's history
        self.load_conversation()

    def load_conversation(self, event=None):
        """Loads the history of the selected person"""
        selected_person = self.person_var.get()
        history_text = self.conversations.get(selected_person, "")
        
        self.chat_history.config(state="normal")
        self.chat_history.delete("1.0", tk.END)
        self.chat_history.insert(tk.END, history_text)
        self.chat_history.config(state="disabled")
        self.chat_history.yview(tk.END)

    def add_new_person(self):
        """Pops up a dialog to add a new contact to the list"""
        # Simpledialog is part of standard tkinter and already imported in your app
        new_name = simpledialog.askstring("Add Contact", "Enter the person's name:")
        
        if new_name:
            new_name = new_name.strip()
            # Prevent adding blank names or duplicates
            if new_name and new_name not in self.conversations:
                # Initialize empty chat history for this person
                self.conversations[new_name] = ""
                
                # Update the dropdown menu values with the new list
                self.dropdown['values'] = list(self.conversations.keys())
                
                # Automatically select the newly created contact
                self.person_var.set(new_name)
                self.load_conversation()
            elif new_name in self.conversations:
                messagebox.showinfo("Info", "This contact already exists!")

    def send_message(self, event=None):
        message = self.msg_entry.get().strip()
        selected_person = self.person_var.get()
        
        if message:
            import datetime
            current_time = datetime.datetime.now().strftime("%H:%M")
            formatted_msg = f"You [{current_time}]:\n{message}\n\n"
            
            # Save message to this specific person's history log
            self.conversations[selected_person] += formatted_msg
            
            # Refresh view
            self.load_conversation()
            self.msg_entry.delete(0, "end")

# ------------------------------------------------------------------ #
# Assistant tab — a small rule-based helper for the app
# ------------------------------------------------------------------ #
 
# ------------------------------------------------------------------ #
# Rule-Based "Smart" Assistant Tab (No AI API required)
# ------------------------------------------------------------------ #

class AssistantTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="Paper.TFrame")

        # --- Header Title ---
        ttk.Label(self, text="Aerii Workspace Assistant", font=FONT_TITLE, background=PAPER, foreground=INK).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        ttk.Label(
            self, 
            text="Local Automated Assistant — Ask for summaries, note help, or quick actions.", 
            font=FONT_UI, 
            background=PAPER, 
            foreground=INK_SOFT,
        ).pack(anchor="w", padx=16, pady=(0, 10))

        # --- Conversation Feed (Scrolled Text) ---
        from tkinter import scrolledtext
        chat_frame = ttk.Frame(self, style="Panel.TFrame")
        chat_frame.pack(fill="both", expand=True, padx=16)

        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, 
            font=FONT_BODY, 
            wrap="word", 
            bg=PANEL, 
            fg=INK, 
            relief="flat", 
            padx=12, 
            pady=12, 
            state="disabled"
        )
        self.chat_display.pack(fill="both", expand=True)

        # Apply message UI tags
        self.chat_display.tag_configure("user", foreground=ACCENT, font=FONT_UI_BOLD)
        self.chat_display.tag_configure("assistant", foreground=RED, font=FONT_UI_BOLD)
        self.chat_display.tag_configure("body", foreground=INK, font=FONT_BODY)

        # --- Message Input Row ---
        input_row = ttk.Frame(self, style="Paper.TFrame")
        input_row.pack(fill="x", padx=16, pady=12)

        self.input_var = tk.StringVar()
        self.entry = ttk.Entry(input_row, textvariable=self.input_var, font=FONT_UI)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", self.process_message)

        self.send_btn = ttk.Button(input_row, text="Ask", command=self.process_message)
        self.send_btn.pack(side="right")

        # Welcome Message
        self.append_message("Assistant", "Hello! I am your local built-in workspace assistant. Try asking me to 'summarize notes', check the 'time', or type 'help' to see what I can do!")

    def append_message(self, sender, text):
        """Appends messages cleanly with tags."""
        self.chat_display.config(state="normal")
        if sender == "You":
            self.chat_display.insert(tk.END, f"\n{sender}\n", "user")
        else:
            self.chat_display.insert(tk.END, f"\n{sender}\n", "assistant")
        
        self.chat_display.insert(tk.END, f"{text}\n", "body")
        self.chat_display.config(state="disabled")
        self.chat_display.yview(tk.END)

    def process_message(self, event=None):
        """Processes the input message locally using keyword heuristics."""
        user_text = self.input_var.get().strip()
        if not user_text:
            return

        # Display user text instantly
        self.append_message("You", user_text)
        self.input_var.set("")

        # Normalize text for simple matching
        clean_text = user_text.lower()

        # --- RULE ENGINE MATCHING ---
        if "help" in clean_text or "what can you do" in clean_text:
            reply = ("I am a local rule-matching assistant! You can use these triggers:\n"
                     "• 'time' or 'date' — To check current scheduling info.\n"
                     "• 'summarize' — To get statistics on your workspace.\n"
                     "• 'clear' — To clear this chat history log.\n"
                     "• 'hello' or 'hi' — For a friendly greeting.")

        elif "hello" in clean_text or "hi" in clean_text:
            reply = "Hello there! Hope your workspace tasks are going smoothly today. How can I help?"

        elif "time" in clean_text or "date" in clean_text:
            import datetime
            now = datetime.datetime.now()
            reply = f"The current system time is {now.strftime('%H:%M:%S')} on {now.strftime('%B %d, %Y')}."

        elif "summarize" in clean_text or "notes" in clean_text:
            # You can extract real stats from your app controller data state loops!
            if hasattr(self.app, 'notes_tab') and hasattr(self.app.notes_tab, 'notes_listbox'):
                total_notes = self.app.notes_listbox.size()
                reply = f"📊 Workspace Status Summary:\n• Total notes stored: {total_notes}\n• Main environment status: Running locally and secure."
            else:
                reply = "📊 Workspace Status Summary:\n• System state: Operational\n• Network: Local offline deck."

        elif "clear" in clean_text:
            self.chat_display.config(state="normal")
            self.chat_display.delete("1.0", tk.END)
            self.chat_display.config(state="disabled")
            return

        else:
            # Smart default fallback
            reply = f"I noticed you mentioned '{user_text}', but I don't have a local rule mapped for that phrase yet. Try asking for 'help' to see my supported keywords!"

        # Deliver response instantly without latency
        self.append_message("Assistant", reply)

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
 
#-------------------------------------------------------------------#
# Username
#-------------------------------------------------------------------#

def add_new_person(self):
        """Pops up a dialog to add a new contact with a unique name"""
        new_name = simpledialog.askstring("Add Contact", "Enter the person's name:")
        
        if new_name:
            new_name = new_name.strip()
            
            # 1. Prevent completely blank entries
            if not new_name:
                messagebox.showwarning("Warning", "Name cannot be empty!")
                return
                
            # 2. Check if the username already exists (Case-Insensitive Check)
            # This prevents matching "Alex" and "alex" as two different people
            existing_names_lower = [name.lower() for name in self.conversations.keys()]
            
            if new_name.lower() in existing_names_lower:
                messagebox.showerror("Duplicate Name", f"The username '{new_name}' is already taken. Please choose a unique name.")
                return
            
            # 3. If it passes the checks, add the unique user
            self.conversations[new_name] = ""
            
            # Update dropdown menu values with the new list
            self.dropdown['values'] = list(self.conversations.keys())
            
            # Automatically switch the view to the new contact
            self.person_var.set(new_name)
            self.load_conversation()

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