#!/usr/bin/env bash
set -euo pipefail
echo "=== CERTS ==="
ls -la /shared/certs
openssl verify -CAfile /shared/certs/ca.crt /shared/certs/server.crt /shared/certs/client.crt || true

echo "=== LOGS ==="
ls -lh /shared/logs/*.jsonl /shared/logs/suricata/eve.json 2>/dev/null || true

echo "=== NAC / RADIUS PROBE ==="
python3 /shared/freeradius/radius_nac_tls_probe.py 2>/dev/null || true

echo "=== HTTPS :8443 ==="
for ip in 10.10.13.10 10.10.13.20 10.30.2.10 10.20.20.20; do
  printf "%s -> " "$ip"
  curl -sk --cacert /shared/certs/ca.crt --max-time 2 "https://${ip}:8443/health" || echo "DOWN"
done

echo "=== EVEBOX :5636 ==="
curl -s --max-time 2 http://10.10.12.10:5636 || echo "DOWN"
