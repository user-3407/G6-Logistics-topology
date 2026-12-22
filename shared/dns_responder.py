import os, re, socket, struct, time

CONF_PATH = "/shared/dnsmasq.conf"
LOG_PATH = "/shared/logs/dnsmasq.log"
HOST, PORT = "0.0.0.0", 53

def load_records():
    records = {}
    if not os.path.exists(CONF_PATH):
        return records
    pat = re.compile(r"^\s*address=/([^/]+)/([0-9.]+)\s*$")
    with open(CONF_PATH, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = pat.match(line)
            if m:
                records[m.group(1).lower().rstrip(".")] = m.group(2)
    return records

def log_line(msg):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")

def parse_qname(pkt, off):
    labels = []
    while off < len(pkt):
        ln = pkt[off]
        off += 1
        if ln == 0:
            break
        labels.append(pkt[off:off+ln].decode("utf-8", errors="ignore"))
        off += ln
    return ".".join(labels).lower(), off

def build_response(pkt, records):
    if len(pkt) < 12:
        return None
    txid = pkt[:2]
    qname, off = parse_qname(pkt, 12)
    if off + 4 > len(pkt):
        return None
    qtype, qclass = struct.unpack("!HH", pkt[off:off+4])
    question = pkt[12:off+4]
    ip = records.get(qname)
    if qtype == 1 and ip:
        flags = b"\x81\x80"
        counts = struct.pack("!HHHH", 1, 1, 0, 0)
        answer = struct.pack("!HHHLH", 0xC00C, 1, 1, 60, 4) + socket.inet_aton(ip)
        log_line(f"query {qname} -> {ip}")
        return txid + flags + counts + question + answer
    flags = b"\x81\x83"
    counts = struct.pack("!HHHH", 1, 0, 0, 0)
    log_line(f"nxdomain {qname}")
    return txid + flags + counts + question

def main():
    records = load_records()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    log_line(f"started dns_responder with {len(records)} records")
    while True:
        data, addr = sock.recvfrom(4096)
        resp = build_response(data, records)
        if resp:
            sock.sendto(resp, addr)

if __name__ == "__main__":
    main()
