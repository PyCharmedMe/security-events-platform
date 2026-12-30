import re
import time
import subprocess
import requests

INGESTOR_URL = "http://localhost:5000/event"
LOG_FILES = ["/var/log/auth.log", "/var/log/ufw.log"]

SSH_FAIL_RE = re.compile(r"Failed password for (?:invalid user )?(\S+) from ([\d.]+)")
SSH_OK_RE   = re.compile(r"Accepted \S+ for (\S+) from ([\d.]+)")
UFW_BLOCK_RE = re.compile(r"\[UFW BLOCK\].*SRC=([\d.]+).*DPT=(\d+)")

def send_event(event_type, source, details):
    payload = {"type": event_type, "source": source, "details": details}
    try:
        r = requests.post(INGESTOR_URL, json=payload, timeout=2)
        print(f"[{r.status_code}] {event_type} | {source} | {details}")
    except requests.RequestException as e:
        print(f"[ERR] Could not reach ingestor: {e}")

def parse_line(line):
    if m := SSH_FAIL_RE.search(line):
        user, ip = m.groups()
        send_event("login_failure", ip, f"Real SSH failed login for user '{user}'")
    elif m := SSH_OK_RE.search(line):
        user, ip = m.groups()
        send_event("normal_login", ip, f"Real SSH login succeeded for user '{user}'")
    elif m := UFW_BLOCK_RE.search(line):
        ip, port = m.groups()
        send_event("port_scan", ip, f"UFW blocked connection attempt to port {port}")

def main():
    existing = [f for f in LOG_FILES if subprocess.run(["test", "-f", f]).returncode == 0]
    if not existing:
        print("No supported log files found.")
        return

    print(f"Monitoring live logs: {', '.join(existing)} -> {INGESTOR_URL}")
    proc = subprocess.Popen(["tail", "-F", "-n", "0", *existing], stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        parse_line(line.strip())

if __name__ == "__main__":
    main()