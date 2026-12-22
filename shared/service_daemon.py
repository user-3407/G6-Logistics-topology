#!/usr/bin/env python3
import sys, json, socket, threading, datetime, os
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

def run_udp_radius(role, ip, port, log_file, secret="labsecret"):
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("0.0.0.0", port))
    while True:
        data, addr = srv.recvfrom(4096)
        text = data.decode(errors="replace")
        valid = (secret in text) and ("reject" not in text.lower())
        verdict = "Access-Accept" if valid else "Access-Reject"
        log_event(log_file, {"proto": "udp-radius", "port": port, "client": addr[0], "verdict": verdict, "raw": text[:200]})
        resp_code = b"\x02" if valid else b"\x03"
        ident = data[1:2] if len(data) > 1 else b"\x01"
        srv.sendto(resp_code + ident + verdict.encode(), addr)

if __name__ == "__main__":
    mode = sys.argv[1]
    role = sys.argv[2]
    ip = sys.argv[3]
    port = int(sys.argv[4])
    log_file = sys.argv[5]
    if mode == "http":
        run_http(role, ip, port, log_file)
    elif mode == "radius":
        secret = sys.argv[6] if len(sys.argv) > 6 else "labsecret"
        run_udp_radius(role, ip, port, log_file, secret)
