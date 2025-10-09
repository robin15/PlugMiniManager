from flask import Flask, request, redirect, url_for, render_template, jsonify
import asyncio
import json
import os
from PowerCtrl import control_plug, COMMAND_ON, COMMAND_OFF, get_plug_status

app = Flask(__name__)

DATA_FILE = "plugs.json"

def load_plugs():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_plugs():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(plugs, f, ensure_ascii=False, indent=2)

plugs = load_plugs()

@app.route("/")
def index():
    return render_template("index.html", plugs=plugs, enumerate=enumerate)

@app.route("/api/statuses")
def api_statuses():
    results = []
    for plug in plugs:
        try:
            status = asyncio.run(get_plug_status(plug["mac"]))
        except Exception as e:
            status = "未接続"
            print(f"状態取得失敗: {plug['mac']} -> {e}")
        results.append({
            "mac": plug["mac"],
            "status": status
        })
    return jsonify(results)

@app.route("/add", methods=["GET", "POST"])
def add_plug():
    if request.method == "POST":
        name = request.form["name"]
        mac  = request.form["mac"]
        plugs.append({"name": name, "mac": mac})
        save_plugs()
        return redirect(url_for("index"))
    return render_template("add.html")

@app.route("/edit/<int:idx>", methods=["GET", "POST"])
def edit_plug(idx):
    if idx < 0 or idx >= len(plugs):
        return "Not Found", 404
    if request.method == "POST":
        plugs[idx]["name"] = request.form["name"]
        plugs[idx]["mac"]  = request.form["mac"]
        save_plugs()
        return redirect(url_for("index"))
    return render_template("edit.html", plug=plugs[idx], idx=idx)

@app.route("/on/<int:idx>", methods=["POST"])
def turn_on(idx):
    plug = plugs[idx]
    asyncio.run(control_plug(COMMAND_ON, plug["mac"]))
    return redirect(url_for("index"))

@app.route("/off/<int:idx>", methods=["POST"])
def turn_off(idx):
    plug = plugs[idx]
    asyncio.run(control_plug(COMMAND_OFF, plug["mac"]))
    return redirect(url_for("index"))

@app.route("/delete/<int:idx>", methods=["POST"])
def delete_plug(idx):
    plugs.pop(idx)
    save_plugs()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
