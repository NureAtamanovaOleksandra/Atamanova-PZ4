from datetime import datetime, timezone
from math import isfinite
from threading import Lock
import os
from flask import Flask, render_template, request

app = Flask(__name__)
latest_temperature = None
temperature_history = []
state_lock = Lock()

@app.get("/")
def index():
    with state_lock:
        latest = latest_temperature
        history = list(temperature_history)
    return render_template("index.html", latest_temperature=latest,
                           temps=history, now=datetime.now(timezone.utc))

@app.post("/add_temperature")
def add_temperature():
    global latest_temperature
    if not request.is_json:
        return {"status": "error", "message": "Use application/json"}, 415
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"status": "error", "message": "Expected JSON object"}, 400
    value = data.get("temperature")
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not isfinite(value) or not -55 <= value <= 125):
        return {"status": "error", "message": "Invalid temperature"}, 400
    with state_lock:
        latest_temperature = float(value)
        temperature_history.append({"value": float(value),
                                    "time": datetime.now(timezone.utc)})
        del temperature_history[:-10]
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
