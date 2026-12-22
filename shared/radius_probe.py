#!/usr/bin/env python3
import sys, socket

target_ip = sys.argv[1]
port = int(sys.argv[2])
payload = sys.argv[3].encode()

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2.0)
s.sendto(payload, (target_ip, port))
try:
    resp, _ = s.recvfrom(1024)
    print("RESP:", resp[1:].decode(errors="replace"))
except socket.timeout:
    print("RESP: TIMEOUT/DROPPED")
