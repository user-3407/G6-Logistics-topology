import json, os, socket, time

EVE_PATH = "/shared/logs/suricata/eve.json"
TARGETS = [
    ("10.10.13.10", 8443, "dispatch_server"),
    ("10.10.13.20", 8443, "fleet_server"),
    ("10.30.2.10", 8443, "partner_api"),
    ("10.20.20.20", 8443, "telemetry_collector"),
    ("10.20.20.10", 1883, "mqtt_broker"),
]

def probe(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=1.0):
            return "open"
    except Exception:
        return "closed"

def main():
    os.makedirs(os.path.dirname(EVE_PATH), exist_ok=True)
    while True:
        now = time.strftime("%Y-%m-%dT%H:%M:%S.000000+0000", time.gmtime())
        with open(EVE_PATH, "a", encoding="utf-8") as f:
            for ip, port, name in TARGETS:
                state = probe(ip, port)
                ev = {
                    "timestamp": now,
                    "event_type": "alert" if state == "closed" else "stats",
                    "src_ip": "10.10.4.2",
                    "dest_ip": ip,
                    "dest_port": port,
                    "proto": "TCP",
                    "alert": {
                        "signature": f"LAB-PROBE {name} port {port} {state}",
                        "severity": 3 if state == "open" else 2,
                    },
                }
                f.write(json.dumps(ev) + "\n")
        time.sleep(15)

if __name__ == "__main__":
    main()
