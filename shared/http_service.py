#!/usr/bin/env python3
import sys, json, threading, datetime, os
from http.server import BaseHTTPRequestHandler, HTTPServer

def log_event(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps({"ts": datetime.datetime.utcnow().isoformat() + "Z", **payload}) + "\n")

def run_http(role, ip, port, log_file):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"service": role, "status": "ok", "ip": ip, "path": self.path}).encode()
            log_event(log_file, {"method": "GET", "path": self.path, "client": self.client_address[0]})
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode(errors="replace")
            log_event(log_file, {"method": "POST", "path": self.path, "client": self.client_address[0], "body": raw})
            body = json.dumps({"service": role, "accepted": True}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    run_http(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
