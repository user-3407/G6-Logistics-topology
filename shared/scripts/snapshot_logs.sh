#!/usr/bin/env bash
set -euo pipefail

STAMP="${1:-$(date +%F_%H%M%S)}"
if [ -d /shared/logs ] && [ -w /shared ]; then
  SRC="/shared/logs"
  BASE="/shared/logs_archive"
else
  SRC="${HOME}/Lab/shared/logs"
  BASE="${HOME}/Lab/shared/logs_archive"
fi

DEST="${BASE}/${STAMP}"
mkdir -p "${DEST}"
cp -a "${SRC}/." "${DEST}/" 2>/dev/null || true
echo "Archived logs to ${DEST}"
