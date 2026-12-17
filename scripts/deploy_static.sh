#!/usr/bin/env bash
# Build Astro static site and refresh the homelab-fix nginx container on Tower.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="nginx:alpine"
CONTAINER="homelab-fix"
HOST_PORT=8098

if [[ -f "$ROOT/.env.partners" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env.partners"
  set +a
fi

echo "Building site in $ROOT ..."
docker run --rm -v "$ROOT:/site" -w /site \
  -e PUBLIC_ADSENSE_CLIENT="${PUBLIC_ADSENSE_CLIENT:-}" \
  -e PUBLIC_ADSENSE_SLOT_ARTICLE="${PUBLIC_ADSENSE_SLOT_ARTICLE:-}" \
  -e PUBLIC_ADSENSE_SLOT_SIDEBAR="${PUBLIC_ADSENSE_SLOT_SIDEBAR:-}" \
  -e HOME=/site/.cache-home \
  node:22-alpine sh -c \
  'rm -rf dist && (npm ci 2>/dev/null || npm install) && npm run build'

echo "Verifying static export (refusing deploy if incomplete) ..."
bash "$ROOT/scripts/verify_static_dist.sh"

if docker ps -a --format '{{.Names}}' | grep -qx "$CONTAINER"; then
  docker rm -f "$CONTAINER" >/dev/null
fi

docker run -d \
  --name "$CONTAINER" \
  --restart unless-stopped \
  -p "0.0.0.0:${HOST_PORT}:80" \
  -v "$ROOT/dist:/usr/share/nginx/html:ro" \
  -v "$ROOT/deploy/nginx.conf:/etc/nginx/conf.d/default.conf:ro" \
  "$IMAGE"

echo "OK — LAN http://192.168.0.100:${HOST_PORT}/"