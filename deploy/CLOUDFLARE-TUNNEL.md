# Homelab Fix · Tower + Cloudflare tunnel

## LAN (live after `scripts/deploy_static.sh`)

- **URL:** http://192.168.0.100:8098/
- **Container:** `homelab-fix` (nginx:alpine, serves `dist/`)

## Public hostname (Zero Trust dashboard)

Your tunnel is **`Unraid-Cloudflared-Tunnel`** (host network). Ingress is configured in Cloudflare, not in the Unraid appdata folder.

1. [Cloudflare Zero Trust](https://one.dash.cloudflare.com/) → **Networks** → **Tunnels** → your Tower tunnel → **Configure** → **Public Hostname** → **Add** (or edit).
2. **Public URL:** `dipolar.cc` — use **@** (apex) on `dipolar.cc` for AdSense / canonical site (2026-12-07).
3. **Service type:** HTTP
4. **URL:** `http://127.0.0.1:8098` (same pattern as helpdesk on `127.0.0.1:8096`)
5. Save. Test https://dipolar.cc/
6. **Optional:** Keep `homelab.dipolar.cc` as a second hostname or add a Cloudflare redirect rule → `https://dipolar.cc` so old links still work.

After the hostname exists, run `scripts/deploy_static.sh` again so `astro.config.mjs` (`site: https://dipolar.cc`) and sitemap URLs match production.

## Redeploy after content changes

```bash
bash /data/.openmausbot/workspaces/a9d4e8b4-af6b-46c6-9cb9-1364f9dc7410/homelab-site/scripts/deploy_static.sh
```