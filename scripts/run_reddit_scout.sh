#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TIMEFRAME="${1:-week}"
if command -v python3 >/dev/null 2>&1; then
  exec python3 "${ROOT}/scripts/reddit_scout.py" "$TIMEFRAME"
fi
exec docker run --rm \
  -v "${ROOT}/scripts:/scripts:ro" \
  -e REDDIT_CLIENT_ID="${REDDIT_CLIENT_ID:-}" \
  -e REDDIT_CLIENT_SECRET="${REDDIT_CLIENT_SECRET:-}" \
  python:3-alpine python3 /scripts/reddit_scout.py "$TIMEFRAME"