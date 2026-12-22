#!/usr/bin/env python3
import json, os, ssl, time
from http.server import BaseHTTPRequestHandler, HTTPServer

NODE = os.environ.get("LAB_NODE", "api_node")
PORT = int(os.environ.get("LAB_PORT", "8080"))
TLS_PORT = int(os.environ.get("LAB_TLS_PORT", "8443"))
USE_TLS = os.environ.get("LAB_USE_TLS", "1") == "1"
TOKEN = "lab-api-token-2026"
LOG_FILE = f"/shared/logs/{NODE}.jsonl"

if os.path.exists("/shared/secrets.env"):
    with open("/shared/secrets.env") as f:
        for line in f:
            if line.startswith("API_TOKEN="):
                TOKEN = line.strip().split("=", 1)[1]

def log_event(event):
    os.makedirs("/shared/logs", exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"node": NODE, "status": "ok", "tls": USE_TLS, "ts": time.time()})
            return
        if self.path in ("/dispatch", "/telemetry", "/secure"):
            auth = self.headers.get("Authorization", "")
            if auth != f"Bearer {TOKEN}":
                log_event({"node": NODE, "path": self.path, "src": self.client_address[0], "code": 401, "tls": USE_TLS, "ts": time.time()})
                self._send(401, {"error": "unauthorized"})
                return
        log_event({"node": NODE, "path": self.path, "src": self.client_address[0], "code": 200, "tls": USE_TLS, "ts": time.time()})
        self._send(200, {"node": NODE, "path": self.path, "status": "ok", "tls": USE_TLS, "ts": time.time()})

    def log_message(self, fmt, *args):
        return

if __name__ == "__main__":
    bind_port = TLS_PORT if USE_TLS else PORT
    srv = HTTPServer(("0.0.0.0", bind_port), Handler)
    if USE_TLS and os.path.exists("/shared/certs/server.crt") and os.path.exists("/shared/certs/server.key"):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain("/shared/certs/server.crt", "/shared/certs/server.key")
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    log_event({"node": NODE, "event": "startup", "port": bind_port, "tls": USE_TLS, "ts": time.time()})
    srv.serve_forever()
