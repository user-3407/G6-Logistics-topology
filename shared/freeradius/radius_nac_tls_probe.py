#!/usr/bin/env python3
import json, os, ssl, time
LOG = "/shared/logs/radius.jsonl"
CA = "/shared/certs/ca.crt"
CLIENT_CRT = "/shared/certs/client.crt"
CLIENT_KEY = "/shared/certs/client.key"

event = {
    "node": "freeradius",
    "mode": "NAC-TLS/EAP-TLS-check",
    "ca_present": os.path.exists(CA),
    "client_cert_present": os.path.exists(CLIENT_CRT),
    "client_key_present": os.path.exists(CLIENT_KEY),
    "ts": time.time(),
}
os.makedirs("/shared/logs", exist_ok=True)
with open(LOG, "a") as f:
    f.write(json.dumps(event) + "\n")
print(json.dumps(event))
