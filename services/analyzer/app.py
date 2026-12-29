import os
import requests
from flask import Flask, jsonify, render_template_string

INGESTOR_URL = os.getenv("INGESTOR_URL", "http://ingestor:5000/events")

app = Flask(__name__)

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Mini SIEM - Security Events</title>
  <style>
    body { font-family: monospace; background: #0f172a; color: #e2e8f0; padding: 24px; }
    h1 { color: #38bdf8; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { border: 1px solid #334155; padding: 10px; text-align: left; }
    th { background: #1e293b; }
    .CRITICAL { color: #f87171; font-weight: bold; }
    .HIGH { color: #fb923c; font-weight: bold; }
    .MEDIUM { color: #facc15; font-weight: bold; }
    .LOW { color: #4ade80; }
  </style>
</head>
<body>
  <h1>Mini SIEM - Live Security Events</h1>
  <div id="status">Loading...</div>
  <table>
    <thead>
      <tr><th>Timestamp</th><th>Type</th><th>Source</th><th>Details</th><th>Severity</th></tr>
    </thead>
    <tbody id="events-body"></tbody>
  </table>
  <script>
    async function loadEvents() {
      try {
        const res = await fetch('/analyze');
        const data = await res.json();
        const tbody = document.getElementById('events-body');
        document.getElementById('status').innerText = `Total Events: ${data.length} (auto-refresh: 3s)`;
        tbody.innerHTML = data.slice().reverse().map(e => `
          <tr>
            <td>${e.timestamp || '-'}</td>
            <td>${e.type || 'unknown'}</td>
            <td>${e.source || '-'}</td>
            <td>${e.details || '-'}</td>
            <td class="${e.severity}">${e.severity}</td>
          </tr>
        `).join('');
      } catch (err) {
        document.getElementById('status').innerText = 'Error fetching events';
      }
    }
    loadEvents();
    setInterval(loadEvents, 3000);
  </script>
</body>
</html>
"""

def classify(event):
    event_type = str(event.get("type", "")).lower().strip()
    if event_type in ("brute_force", "sql_injection", "malware_detected"):
        return "CRITICAL"
    if event_type in ("port_scan", "nmap_scan", "unauthorized_access"):
        return "HIGH"
    if event_type in ("login_failure", "suspicious_traffic"):
        return "MEDIUM"
    return "LOW"

@app.route("/")
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route("/analyze")
def analyze():
    try:
        resp = requests.get(INGESTOR_URL, timeout=3)
        resp.raise_for_status()
        events = resp.json()
    except requests.RequestException as exc:
        return jsonify({"error": f"Failed to reach ingestor: {exc}"}), 502

    analyzed = [{**e, "severity": classify(e)} for e in events]
    return jsonify(analyzed)

@app.route("/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)