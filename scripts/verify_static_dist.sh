#!/usr/bin/env bash
# Fail if dist/ is not a complete Astro static export (prevents 403 homepage).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIST="$ROOT/dist"

if [[ ! -d "$DIST" ]]; then
  echo "verify_static_dist: missing $DIST" >&2
  exit 1
fi

# Incomplete builds sometimes leave SSR-style junk (pages/, chunks/) without index.html.
if [[ -d "$DIST/pages" && ! -f "$DIST/index.html" ]]; then
  echo "verify_static_dist: dist/pages present but no index.html — refusing deploy" >&2
  exit 1
fi

required=(
  "$DIST/index.html"
  "$DIST/ads.txt"
  "$DIST/disclosure/index.html"
  "$DIST/favicon.svg"
  "$DIST/guides/unraid-immich-family-backup/index.html"
  "$DIST/posts/unraid-immich-family-backup/index.html"
)

for path in "${required[@]}"; do
  if [[ ! -f "$path" ]]; then
    echo "verify_static_dist: missing required artifact: $path" >&2
    exit 1
  fi
done

post_count="$(find "$DIST/guides" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')"
if [[ "${post_count:-0}" -lt 1 ]]; then
  echo "verify_static_dist: expected guides under dist/guides/, found $post_count" >&2
  exit 1
fi

echo "verify_static_dist: OK ($post_count guide routes)"