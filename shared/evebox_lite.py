#!/usr/bin/env python3
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

EVE = "/shared/logs/suricata/eve.json"
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        lines = []
        if os.path.exists(EVE):
            with open(EVE) as f:
                lines = f.readlines()[-50:]
        body = json.dumps({"service": "evebox_lite", "alert_count": len(lines), "recent": [l.strip() for l in lines]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): return

HTTPServer(("0.0.0.0", 5636), H).serve_forever()
