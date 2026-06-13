import datetime
import json
import os
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Aerii_data.json"

DEFAULT_DATA = {
    "notes": [
        {
            "id": 1,
            "title": "Welcome!",
            "content": "This is Aerii on the web. Start writing notes or open chat rooms to stay connected.",
        },
    ],
    "events": {
        "Mon-9": {"title": "Algorithms lecture", "category": "Study"},
        "Wed-13": {"title": "Lunch with Priya", "category": "Social"},
    },
    "meetings": [],
    "chat_rooms": {"General": []},
    "published": [],
    "settings": {
        "theme_name": "Paper",
        "body_font": "Georgia",
        "ui_font": "Segoe UI",
        "base_size": 12,
    },
    "next_note_id": 2,
}

THEME_CHOICES = ["Paper", "Midnight", "Slate", "Sunset"]
STICKERS = [
    ("Smileys", ["😀", "😃", "😄", "😁", "😆", "😂", "🥰", "😍", "🤩", "😎"]),
    ("Animals", ["🐶", "🐱", "🦊", "🐻", "🐼", "🐨", "🐯", "🦁", "🐸", "🐵"]),
    ("Nature", ["🌸", "🌼", "🌻", "🌲", "🌳", "🌴", "🌵", "🍀", "🍁", "🌈"]),
    ("Food", ["🍎", "🍌", "🍓", "🍕", "🍔", "🍟", "🍰", "🍦", "🍩", "☕"]),
    ("Symbols", ["❤️", "✨", "🌟", "🎉", "🎈", "🔥", "💡", "🎵", "🎯", "✅"]),
]

app = Flask(__name__, template_folder="templates", static_folder="static")


@app.route('/service-worker.js')
def service_worker():
    return send_from_directory(app.static_folder, 'service-worker.js')


def load_data():
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
            data.setdefault("notes", [])
            data.setdefault("events", {})
            data.setdefault("meetings", [])
            data.setdefault("chat_rooms", {"General": []})
            data.setdefault("published", [])
            data.setdefault("settings", DEFAULT_DATA["settings"].copy())
            data.setdefault("next_note_id", (max((n.get("id", 0) for n in data["notes"]), default=0) + 1))
            return data
        except (json.JSONDecodeError, OSError):
            pass
    return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data):
    try:
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as exc:
        print(f"Could not save data: {exc}")


def timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def current_room_name(data, room_name=None):
    rooms = sorted(data.get("chat_rooms", {}).keys())
    if room_name and room_name in rooms:
        return room_name
    return rooms[0] if rooms else "General"


@app.route("/")
def index():
    data = load_data()
    note_id = request.args.get("note_id", type=int) or (data["notes"][0]["id"] if data["notes"] else None)
    room_name = current_room_name(data, request.args.get("room"))
    selected_note = next((note for note in data["notes"] if note["id"] == note_id), data["notes"][0] if data["notes"] else None)
    return render_template(
        "index.html",
        data=data,
        selected_note=selected_note,
        room_name=room_name,
        themes=THEME_CHOICES,
        stickers=STICKERS,
    )


@app.route("/notes/save", methods=["POST"])
def save_note():
    data = load_data()
    note_id = request.form.get("note_id", type=int)
    title = request.form.get("title", "").strip() or "Untitled note"
    content = request.form.get("content", "")
    if note_id:
        for note in data["notes"]:
            if note["id"] == note_id:
                note["title"] = title
                note["content"] = content
                break
    else:
        note_id = data["next_note_id"]
        data["notes"].append({"id": note_id, "title": title, "content": content})
        data["next_note_id"] = note_id + 1
    save_data(data)
    return redirect(url_for("index", note_id=note_id, tab="notes"))


@app.route("/notes/delete", methods=["POST"])
def delete_note():
    data = load_data()
    note_id = request.form.get("note_id", type=int)
    data["notes"] = [note for note in data["notes"] if note["id"] != note_id]
    save_data(data)
    return redirect(url_for("index", tab="notes"))


@app.route("/notes/new", methods=["POST"])
def new_note():
    data = load_data()
    note_id = data["next_note_id"]
    data["notes"].append({"id": note_id, "title": "New note", "content": ""})
    data["next_note_id"] = note_id + 1
    save_data(data)
    return redirect(url_for("index", note_id=note_id, tab="notes"))


@app.route("/chat/create_room", methods=["POST"])
def create_room():
    data = load_data()
    name = request.form.get("room_name", "").strip()
    if name and name not in data["chat_rooms"]:
        data["chat_rooms"][name] = []
        save_data(data)
    return redirect(url_for("index", room=name, tab="chat"))


@app.route("/chat/delete_room", methods=["POST"])
def delete_room():
    data = load_data()
    room_name = request.form.get("room_name")
    if room_name in data["chat_rooms"] and len(data["chat_rooms"]) > 1:
        data["chat_rooms"].pop(room_name, None)
        save_data(data)
    return redirect(url_for("index", tab="chat"))


@app.route("/chat/send", methods=["POST"])
def send_message():
    data = load_data()
    room_name = request.form.get("room_name")
    message = request.form.get("message", "").strip()
    if room_name and message:
        rooms = data.setdefault("chat_rooms", {})
        rooms.setdefault(room_name, []).append({
            "who": "You",
            "text": message,
            "ts": timestamp(),
        })
        save_data(data)
    return redirect(url_for("index", room=room_name, tab="chat"))


@app.route("/settings/apply", methods=["POST"])
def apply_settings():
    data = load_data()
    settings = data.setdefault("settings", DEFAULT_DATA["settings"].copy())
    theme_name = request.form.get("theme_name", "Paper")
    if theme_name not in THEME_CHOICES:
        theme_name = "Paper"
    settings["theme_name"] = theme_name
    settings["body_font"] = request.form.get("body_font", "Georgia")
    settings["ui_font"] = request.form.get("ui_font", "Segoe UI")
    settings["base_size"] = int(request.form.get("base_size", 12))
    save_data(data)
    return redirect(url_for("index", tab="settings"))


@app.route("/stickers/insert", methods=["POST"])
def insert_sticker():
    data = load_data()
    note_id = request.form.get("note_id", type=int)
    sticker = request.form.get("sticker", "")
    for note in data["notes"]:
        if note["id"] == note_id:
            note["content"] += sticker
            break
    save_data(data)
    return redirect(url_for("index", note_id=note_id, tab="stickers"))


@app.route("/publish/add", methods=["POST"])
def add_published():
    data = load_data()
    pub_type = request.form.get("publish_type", "message")
    title = request.form.get("publish_title", "Untitled").strip() or "Untitled"
    author = request.form.get("publish_author", "You").strip() or "You"
    content = request.form.get("publish_content", "").strip()
    item = {
        "id": len(data.get("published", [])) + 1,
        "type": pub_type,
        "title": title,
        "author": author,
        "date": datetime.date.today().isoformat(),
        "content": content,
    }
    data.setdefault("published", []).insert(0, item)
    save_data(data)
    return redirect(url_for("index", tab="publish"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=5000)
