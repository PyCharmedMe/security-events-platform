from datetime import datetime, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)
events = []
MAX_EVENTS = 500

@app.route("/event", methods=["POST"])
def ingest_event():
    event = request.get_json(silent=True)
    if not event or not isinstance(event, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    event.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    event.setdefault("source", request.remote_addr)
    events.append(event)

    if len(events) > MAX_EVENTS:
        events.pop(0)

    return jsonify({"status": "event received", "total": len(events)}), 201

@app.route("/events", methods=["GET"])
def get_events():
    return jsonify(events)

@app.route("/events", methods=["DELETE"])
def clear_events():
    events.clear()
    return jsonify({"status": "events cleared"}), 200

@app.route("/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)