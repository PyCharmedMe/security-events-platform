import random
import time
import requests

INGESTOR_URL = "http://localhost:5000/event"

SAMPLE_EVENTS = [
    {"type": "login_failure", "source": "192.168.1.45", "details": "Failed SSH login for user admin"},
    {"type": "port_scan", "source": "10.0.0.23", "details": "Nmap SYN scan detected on ports 22,80,443,5000"},
    {"type": "brute_force", "source": "185.220.101.4", "details": "25 failed login attempts in 10 seconds"},
    {"type": "sql_injection", "source": "172.16.0.12", "details": "Payload: ' OR 1=1-- on /login"},
    {"type": "normal_login", "source": "192.168.1.10", "details": "User idan logged in successfully"},
]

def main():
    print(f"Sending simulated security events to {INGESTOR_URL} (Ctrl+C to stop)...")
    while True:
        event = random.choice(SAMPLE_EVENTS)
        try:
            res = requests.post(INGESTOR_URL, json=event, timeout=3)
            print(f"[{res.status_code}] Sent: {event['type']} from {event['source']}")
        except requests.RequestException as e:
            print(f"Error sending event: {e}")
        time.sleep(3)

if __name__ == "__main__":
    main()