from flask import Flask, request, redirect, url_for, render_template_string
import asyncio
from PowerCtrl import control_plug, COMMAND_ON, COMMAND_OFF

app = Flask(__name__)

# プラグの管理用（name, mac）
plugs = []

TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <title>SwitchBot Plug 管理</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container py-4">
    <h1 class="mb-4">🔌 SwitchBot Plug Mini 管理</h1>
    <a href="{{ url_for('add_plug') }}" class="btn btn-primary mb-3">+ プラグ追加</a>

    {% if not plugs %}
        <div class="alert alert-info">まだプラグが登録されていません。</div>
    {% else %}
        <div class="row">
        {% for i, plug in enumerate(plugs) %}
            <div class="col-md-4">
                <div class="card mb-3 shadow-sm">
                    <div class="card-body">
                        <h5 class="card-title">{{ plug.name }}</h5>
                        <h6 class="card-subtitle mb-2 text-muted">{{ plug.mac }}</h6>
                        <form action="{{ url_for('turn_on', idx=i) }}" method="post" class="d-inline">
                            <button class="btn btn-success btn-sm">ON</button>
                        </form>
                        <form action="{{ url_for('turn_off', idx=i) }}" method="post" class="d-inline">
                            <button class="btn btn-secondary btn-sm">OFF</button>
                        </form>
                        <form action="{{ url_for('delete_plug', idx=i) }}" method="post" class="d-inline">
                            <button class="btn btn-danger btn-sm">削除</button>
                        </form>
                    </div>
                </div>
            </div>
        {% endfor %}
        </div>
    {% endif %}
</div>
</body>
</html>
"""

ADD_TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <title>プラグ追加</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container py-4">
    <h1 class="mb-4">プラグ追加</h1>
    <form method="post" class="card p-3 shadow-sm">
        <div class="mb-3">
            <label class="form-label">名前</label>
            <input type="text" name="name" class="form-control" required>
        </div>
        <div class="mb-3">
            <label class="form-label">MACアドレス</label>
            <input type="text" name="mac" class="form-control" placeholder="58:8C:81:XX:XX:XX" required>
        </div>
        <button type="submit" class="btn btn-primary">追加</button>
        <a href="{{ url_for('index') }}" class="btn btn-outline-secondary">戻る</a>
    </form>
</div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(TEMPLATE, plugs=plugs, enumerate=enumerate)

@app.route("/add", methods=["GET", "POST"])
def add_plug():
    if request.method == "POST":
        name = request.form["name"]
        mac  = request.form["mac"]
        plugs.append({"name": name, "mac": mac})
        return redirect(url_for("index"))
    return render_template_string(ADD_TEMPLATE)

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
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

