#!/usr/bin/env bash
# Benign MegaReview L2/L3 demo suite (slides 125-130)
# Usage: bash /shared/scripts/redteam_suite.sh [sniff|spoof|dos]
MODE="${1:-all}"
TARGET="${2:-10.10.13.10}"

if [[ "$MODE" == "sniff" || "$MODE" == "all" ]]; then
  echo "[1] Slide 125 - Eavesdropping comparison: HTTP (plaintext) vs HTTPS TLS (encrypted)"
  echo "    Run on intermediary node: tcpdump -i any -c 20 -A 'port 8080 or port 8443'"
  curl -s -o /dev/null "http://${TARGET}:8080/health" || true
  curl -sk -o /dev/null "https://${TARGET}:8443/health" || true
fi

if [[ "$MODE" == "spoof" || "$MODE" == "all" ]]; then
  echo "[2] Slides 126-127 - Reverse-path filtering / anti-spoof check"
  sysctl -a 2>/dev/null | grep -E "rp_filter" | head -n 5
fi

if [[ "$MODE" == "dos" || "$MODE" == "all" ]]; then
  echo "[3] Slide 130 - Bounded ICMP rate-limit check (20 fast pings, non-destructive)"
  ping -c 20 -i 0.2 "${TARGET}" || true
fi
