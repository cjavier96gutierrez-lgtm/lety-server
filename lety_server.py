from flask import Flask, request, jsonify
import json, os

app = Flask(__name__)

DB_FILE = "memory_db.json"

# ================= INIT DB =================
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump({}, f, indent=4)

# ================= LOAD / SAVE =================
def load_db():
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)

# ================= USER INIT =================
def get_user(db, user_id):
    if user_id not in db:
        db[user_id] = {
            "chats": {"default": []},
            "active_chat": "default",
            "emotion": {
                "mood": "neutral",
                "relationship": 20
            },
            "personality": {
                "cercania": 25,
                "curiosidad": 40,
                "energia": 50
            }
        }
    return db[user_id]

# ================= HEALTH CHECK =================
@app.route("/test", methods=["GET"])
def test():
    return jsonify({
        "status": "ok",
        "message": "🧠 Lety Memory Server activo"
    })

# ================= CHAT SAVE =================
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_id = data["user_id"]
    message = data["message"]

    db = load_db()
    user = get_user(db, user_id)

    chat_id = user["active_chat"]

    user["chats"].setdefault(chat_id, [])
    user["chats"][chat_id].append({
        "role": "user",
        "text": message
    })

    save_db(db)

    return jsonify({"ok": True})

# ================= CONTEXT =================
@app.route("/context", methods=["POST"])
def context():
    data = request.json
    user_id = data["user_id"]

    db = load_db()
    user = get_user(db, user_id)

    chat_id = user["active_chat"]

    history = user["chats"].get(chat_id, [])[-20:]

    return jsonify({
        "chat": history,
        "emotion": user["emotion"],
        "personality": user["personality"]
    })

# ================= UPDATE STATE =================
@app.route("/update_state", methods=["POST"])
def update_state():
    data = request.json
    user_id = data["user_id"]

    db = load_db()
    user = get_user(db, user_id)

    if "emotion" in data:
        user["emotion"].update(data["emotion"])

    if "personality" in data:
        user["personality"].update(data["personality"])

    save_db(db)

    return jsonify({"ok": True})

# ================= SWITCH CHAT =================
@app.route("/switch_chat", methods=["POST"])
def switch_chat():
    data = request.json
    user_id = data["user_id"]
    chat_id = data["chat_id"]

    db = load_db()
    user = get_user(db, user_id)

    user["active_chat"] = chat_id
    user["chats"].setdefault(chat_id, [])

    save_db(db)

    return jsonify({"ok": True})

# ================= NEW CHAT =================
@app.route("/new_chat", methods=["POST"])
def new_chat():
    data = request.json
    user_id = data["user_id"]

    db = load_db()
    user = get_user(db, user_id)

    import time
    chat_id = str(int(time.time()))

    user["active_chat"] = chat_id
    user["chats"][chat_id] = []

    save_db(db)

    return jsonify({"chat_id": chat_id})

# ================= RUN SERVER =================
if __name__ == "__main__":
    print("🧠 Lety Memory Server corriendo en http://127.0.0.1:8000")
    print("🔎 Test: http://127.0.0.1:8000/test")

    app.run(
        host="127.0.0.1",
        port=8000,
        debug=False
    )