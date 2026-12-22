#!/usr/bin/env python3
import json, os, socket, time

NODE = os.environ.get("LAB_NODE", "vehicle_tracker")
TARGET = os.environ.get("MQTT_TARGET", "10.10.30.20")
while True:
    try:
        with socket.create_connection((TARGET, 1883), timeout=3) as s:
            msg = json.dumps({"vehicle": NODE, "speed_kmh": 62, "ts": time.time()})
            s.sendall(msg.encode())
    except Exception:
        pass
    time.sleep(15)
