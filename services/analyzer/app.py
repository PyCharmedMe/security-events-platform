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
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Mini SIEM | SOC Command Center</title>
  <style>
    :root {
      --bg: #070b14;
      --panel: #0f172a;
      --panel-hover: #162038;
      --border: #1e293b;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --critical: #ef4444;
      --high: #f97316;
      --medium: #eab308;
      --low: #22c55e;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      padding: 20px 28px;
    }

    /* Header */
    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 22px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .brand-icon {
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(135deg, #0ea5e9, #6366f1);
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 18px;
      box-shadow: 0 0 18px rgba(56, 189, 248, 0.35);
    }

    .brand h1 {
      font-size: 20px;
      letter-spacing: 0.5px;
    }

    .brand span {
      font-size: 12px;
      color: var(--muted);
      display: block;
    }

    .controls {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }

    .live-pill {
      display: flex;
      align-items: center;
      gap: 8px;
      background: rgba(34, 197, 94, 0.12);
      border: 1px solid rgba(34, 197, 94, 0.35);
      color: #4ade80;
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
    }

    .live-pill.paused {
      background: rgba(234, 179, 8, 0.12);
      border-color: rgba(234, 179, 8, 0.35);
      color: #facc15;
    }

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: currentColor;
      animation: pulse 1.5s infinite;
    }

    .live-pill.paused .dot { animation: none; }

    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.35; transform: scale(0.8); }
    }

    button {
      background: var(--panel);
      color: var(--text);
      border: 1px solid var(--border);
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
      transition: 0.15s ease;
    }

    button:hover { background: var(--panel-hover); border-color: var(--accent); }
    button.danger:hover { border-color: var(--critical); color: #fca5a5; }

    /* KPI Cards */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 22px;
    }

    .kpi-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      position: relative;
      overflow: hidden;
    }

    .kpi-card::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: var(--card-accent, var(--accent));
    }

    .kpi-label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.8px; }
    .kpi-value { font-size: 32px; font-weight: 700; margin-top: 6px; font-family: ui-monospace, monospace; }
    .kpi-sub { font-size: 12px; color: var(--muted); margin-top: 4px; }

    /* Analytics Row */
    .analytics-grid {
      display: grid;
      grid-template-columns: 1.4fr 1fr;
      gap: 16px;
      margin-bottom: 22px;
    }

    @media (max-width: 900px) {
      .analytics-grid { grid-template-columns: 1fr; }
    }

    .panel {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
    }

    .panel-title {
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--muted);
      margin-bottom: 14px;
      display: flex;
      justify-content: space-between;
    }

    .bar-row {
      display: grid;
      grid-template-columns: 85px 1fr 48px;
      align-items: center;
      gap: 12px;
      margin-bottom: 10px;
      font-size: 13px;
    }

    .bar-track {
      height: 10px;
      background: #1e293b;
      border-radius: 999px;
      overflow: hidden;
    }

    .bar-fill {
      height: 100%;
      border-radius: 999px;
      transition: width 0.35s ease;
    }

    .ip-list { list-style: none; }
    .ip-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 7px 0;
      border-bottom: 1px solid rgba(30, 41, 59, 0.7);
      font-family: ui-monospace, monospace;
      font-size: 13px;
    }
    .ip-item:last-child { border-bottom: none; }
    .ip-count {
      background: rgba(56, 189, 248, 0.15);
      color: var(--accent);
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 12px;
    }

    /* Filter Toolbar */
    .toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 14px;
    }

    .search-input {
      background: #0b1220;
      border: 1px solid var(--border);
      color: var(--text);
      padding: 8px 14px;
      border-radius: 8px;
      width: 280px;
      font-size: 13px;
      outline: none;
    }
    .search-input:focus { border-color: var(--accent); }

    .filter-pills { display: flex; gap: 6px; flex-wrap: wrap; }
    .pill {
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: #0b1220;
      color: var(--muted);
    }
    .pill.active {
      background: var(--accent);
      color: #070b14;
      border-color: var(--accent);
    }

    /* Table */
    .table-wrap {
      overflow-x: auto;
      max-height: 460px;
      overflow-y: auto;
      border-radius: 8px;
      border: 1px solid var(--border);
    }

    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    thead th {
      position: sticky;
      top: 0;
      background: #131d33;
      color: var(--muted);
      text-transform: uppercase;
      font-size: 11px;
      letter-spacing: 0.7px;
      padding: 12px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }

    tbody td {
      padding: 11px 14px;
      border-bottom: 1px solid rgba(30, 41, 59, 0.65);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }

    tbody tr:hover { background: var(--panel-hover); }
    tbody tr.row-CRITICAL { background: rgba(239, 68, 68, 0.05); }
    tbody tr.row-CRITICAL:hover { background: rgba(239, 68, 68, 0.11); }

    .badge {
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.5px;
    }
    .badge-CRITICAL { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.45); }
    .badge-HIGH     { background: rgba(249, 115, 22, 0.18); color: #fb923c; border: 1px solid rgba(249, 115, 22, 0.45); }
    .badge-MEDIUM   { background: rgba(234, 179, 8, 0.18);  color: #facc15; border: 1px solid rgba(234, 179, 8, 0.45); }
    .badge-LOW      { background: rgba(34, 197, 94, 0.18);  color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.45); }

    .ip-tag {
      background: #1e293b;
      padding: 2px 8px;
      border-radius: 5px;
      color: #cbd5e1;
    }

    .empty-state {
      text-align: center;
      padding: 40px;
      color: var(--muted);
    }
  </style>
</head>
<body>

  <header class="topbar">
    <div class="brand">
      <div class="brand-icon">S</div>
      <div>
        <h1>MINI SIEM // SOC COMMAND</h1>
        <span id="last-sync">Connecting to ingestor...</span>
      </div>
    </div>

    <div class="controls">
      <div id="live-pill" class="live-pill">
        <span class="dot"></span>
        <span id="live-text">LIVE STREAM</span>
      </div>
      <button id="toggle-btn" onclick="toggleAutoRefresh()">Pause</button>
      <button onclick="exportJSON()">Export JSON</button>
      <button class="danger" onclick="clearEvents()">Clear Events</button>
    </div>
  </header>

  <section class="kpi-grid">
    <div class="kpi-card" style="--card-accent: #38bdf8;">
      <div class="kpi-label">Total Events</div>
      <div class="kpi-value" id="kpi-total">0</div>
      <div class="kpi-sub">Ingested in memory</div>
    </div>
    <div class="kpi-card" style="--card-accent: #ef4444;">
      <div class="kpi-label">Critical Alerts</div>
      <div class="kpi-value" id="kpi-critical" style="color:#f87171;">0</div>
      <div class="kpi-sub">Immediate action required</div>
    </div>
    <div class="kpi-card" style="--card-accent: #f97316;">
      <div class="kpi-label">High Severity</div>
      <div class="kpi-value" id="kpi-high" style="color:#fb923c;">0</div>
      <div class="kpi-sub">Recon & unauthorized attempts</div>
    </div>
    <div class="kpi-card" style="--card-accent: #a855f7;">
      <div class="kpi-label">Unique Sources</div>
      <div class="kpi-value" id="kpi-ips" style="color:#c084fc;">0</div>
      <div class="kpi-sub">Distinct source IPs</div>
    </div>
  </section>

  <section class="analytics-grid">
    <div class="panel">
      <div class="panel-title"><span>Severity Distribution</span><span id="dist-label">0%</span></div>
      <div class="bar-row">
        <span style="color:#f87171;font-weight:600;">CRITICAL</span>
        <div class="bar-track"><div id="bar-CRITICAL" class="bar-fill" style="width:0%;background:#ef4444;"></div></div>
        <span id="cnt-CRITICAL">0</span>
      </div>
      <div class="bar-row">
        <span style="color:#fb923c;font-weight:600;">HIGH</span>
        <div class="bar-track"><div id="bar-HIGH" class="bar-fill" style="width:0%;background:#f97316;"></div></div>
        <span id="cnt-HIGH">0</span>
      </div>
      <div class="bar-row">
        <span style="color:#facc15;font-weight:600;">MEDIUM</span>
        <div class="bar-track"><div id="bar-MEDIUM" class="bar-fill" style="width:0%;background:#eab308;"></div></div>
        <span id="cnt-MEDIUM">0</span>
      </div>
      <div class="bar-row">
        <span style="color:#4ade80;font-weight:600;">LOW</span>
        <div class="bar-track"><div id="bar-LOW" class="bar-fill" style="width:0%;background:#22c55e;"></div></div>
        <span id="cnt-LOW">0</span>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title"><span>Top Source IPs</span><span>Events</span></div>
      <ul id="top-ips" class="ip-list">
        <li class="ip-item" style="color:var(--muted);">Waiting for telemetry...</li>
      </ul>
    </div>
  </section>

  <section class="panel">
    <div class="toolbar">
      <input type="text" id="search" class="search-input" placeholder="Search IP, event type, payload..." oninput="renderTable()">
      <div class="filter-pills">
        <button class="pill active" onclick="setFilter('ALL', this)">ALL</button>
        <button class="pill" onclick="setFilter('CRITICAL', this)">CRITICAL</button>
        <button class="pill" onclick="setFilter('HIGH', this)">HIGH</button>
        <button class="pill" onclick="setFilter('MEDIUM', this)">MEDIUM</button>
        <button class="pill" onclick="setFilter('LOW', this)">LOW</button>
      </div>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Time (UTC)</th>
            <th>Event Type</th>
            <th>Source IP</th>
            <th>Details / Payload</th>
            <th>Severity</th>
          </tr>
        </thead>
        <tbody id="events-body">
          <tr><td colspan="5" class="empty-state">Waiting for security events...</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <script>
    let allEvents = [];
    let currentFilter = 'ALL';
    let autoRefresh = true;

    function formatTime(iso) {
      if (!iso) return '-';
      const d = new Date(iso);
      return isNaN(d) ? iso : d.toISOString().replace('T', ' ').substring(0, 19);
    }

    function escapeHtml(str) {
      return String(str ?? '-').replace(/[&<>"']/g, m => ({
        '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
      }[m]));
    }

    function setFilter(sev, btn) {
      currentFilter = sev;
      document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      renderTable();
    }

    function toggleAutoRefresh() {
      autoRefresh = !autoRefresh;
      const pill = document.getElementById('live-pill');
      const txt = document.getElementById('live-text');
      const btn = document.getElementById('toggle-btn');
      pill.classList.toggle('paused', !autoRefresh);
      txt.innerText = autoRefresh ? 'LIVE STREAM' : 'PAUSED';
      btn.innerText = autoRefresh ? 'Pause' : 'Resume';
    }

    async function clearEvents() {
      await fetch('/clear', { method: 'DELETE' });
      allEvents = [];
      updateDashboard();
    }

    function exportJSON() {
      const blob = new Blob([JSON.stringify(allEvents, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `siem-events-${Date.now()}.json`;
      a.click();
    }

    function updateDashboard() {
      const total = allEvents.length;
      const counts = { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 };
      const ipMap = {};

      allEvents.forEach(e => {
        counts[e.severity] = (counts[e.severity] || 0) + 1;
        const src = e.source || 'unknown';
        ipMap[src] = (ipMap[src] || 0) + 1;
      });

      document.getElementById('kpi-total').innerText = total;
      document.getElementById('kpi-critical').innerText = counts.CRITICAL;
      document.getElementById('kpi-high').innerText = counts.HIGH;
      document.getElementById('kpi-ips').innerText = Object.keys(ipMap).length;

      ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].forEach(sev => {
        const pct = total ? Math.round((counts[sev] / total) * 100) : 0;
        document.getElementById(`bar-${sev}`).style.width = `${pct}%`;
        document.getElementById(`cnt-${sev}`).innerText = counts[sev];
      });

      const highRiskPct = total ? Math.round(((counts.CRITICAL + counts.HIGH) / total) * 100) : 0;
      document.getElementById('dist-label').innerText = `${highRiskPct}% High/Critical`;

      const topIps = Object.entries(ipMap).sort((a, b) => b[1] - a[1]).slice(0, 5);
      const ipList = document.getElementById('top-ips');
      ipList.innerHTML = topIps.length
        ? topIps.map(([ip, c]) => `<li class="ip-item"><span>${escapeHtml(ip)}</span><span class="ip-count">${c}</span></li>`).join('')
        : '<li class="ip-item" style="color:var(--muted);">No events yet</li>';

      renderTable();
    }

    function renderTable() {
      const q = document.getElementById('search').value.toLowerCase();
      const filtered = allEvents.slice().reverse().filter(e => {
        if (currentFilter !== 'ALL' && e.severity !== currentFilter) return false;
        if (!q) return true;
        return `${e.type} ${e.source} ${e.details} ${e.severity}`.toLowerCase().includes(q);
      });

      const tbody = document.getElementById('events-body');
      if (!filtered.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No matching security events found.</td></tr>';
        return;
      }

      tbody.innerHTML = filtered.map(e => `
        <tr class="row-${e.severity}">
          <td>${formatTime(e.timestamp)}</td>
          <td><strong>${escapeHtml(e.type)}</strong></td>
          <td><span class="ip-tag">${escapeHtml(e.source)}</span></td>
          <td>${escapeHtml(e.details)}</td>
          <td><span class="badge badge-${e.severity}">${e.severity}</span></td>
        </tr>
      `).join('');
    }

    async function loadEvents() {
      if (!autoRefresh) return;
      try {
        const res = await fetch('/analyze');
        allEvents = await res.json();
        document.getElementById('last-sync').innerText = `Last sync: ${new Date().toLocaleTimeString()} • Auto-refresh: 3s`;
        updateDashboard();
      } catch (err) {
        document.getElementById('last-sync').innerText = 'Error: unable to reach analyzer/ingestor';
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

@app.route("/clear", methods=["DELETE"])
def clear_events():
    try:
        resp = requests.delete(INGESTOR_URL, timeout=3)
        resp.raise_for_status()
        return jsonify({"status": "cleared"}), 200
    except requests.RequestException as exc:
        return jsonify({"error": f"Failed to clear events: {exc}"}), 502

@app.route("/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)