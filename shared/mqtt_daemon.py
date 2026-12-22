#!/usr/bin/env python3
import json, os, socket, threading, time

HOST, PORT = "0.0.0.0", 1883
LOG = "/shared/logs/mqtt_broker.jsonl"

def handle(conn, addr):
    try:
        data = conn.recv(4096)
        if data:
            os.makedirs("/shared/logs", exist_ok=True)
            with open(LOG, "a") as f:
                f.write(json.dumps({"node": "mqtt_broker", "src": addr[0], "bytes": len(data), "payload": data.decode(errors="ignore")[:200], "ts": time.time()}) + "\n")
            conn.sendall(b"OK\n")
    except Exception:
        pass
    finally:
        conn.close()

if __name__ == "__main__":
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(32)
    while True:
        c, a = s.accept()
        threading.Thread(target=handle, args=(c, a), daemon=True).start()
