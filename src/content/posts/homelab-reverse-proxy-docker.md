---
title: "Homelab Reverse Proxy on Docker: Caddy, Cloudflare DNS-01, and a Three-Service Stack"
description: "Replace NAS IP:port bookmarks with HTTPS subdomains—run Caddy in Docker Compose, issue TLS certs via Cloudflare DNS-01, and route three internal apps without opening port 80 for ACME."
pubDate: 2026-12-07
tags:
  - reverse-proxy
  - caddy
  - traefik
  - nginx-proxy-manager
  - docker
  - cloudflare
  - tls
  - selfhosted
  - homelab
category: guides
---

## Verdict

**Primary stack: Caddy** on Docker Compose with **Cloudflare DNS-01** for Let's Encrypt. You get one `Caddyfile` to back up in git, automatic HTTPS for each subdomain, and three sample backends (Homepage, Vaultwarden, Uptime Kuma) on an internal `proxy` network. Plan an evening for DNS and token setup; add services by appending site blocks, not by punching new WAN ports for every container.

**Why Caddy over Traefik here:** forum threads about leaving Nginx Proxy Manager often praise Traefik's labels, but the same threads also want a **single config file** they can diff and restore. Caddy's `Caddyfile` matches that story while still fitting Compose. Traefik remains the better default when almost every route is declared with Docker labels across many ephemeral containers—see the comparison figure below.

![HTTPS request flow: browser to Cloudflare (optional), Caddy terminates TLS, HTTP to containers on an internal Docker network](/images/guides/homelab-reverse-proxy-docker/fig-01-request-flow.svg)

## Why leave IP:port (and when NPM is still fine)

| IP:port habit | What you gain with a reverse proxy |
| --- | --- |
| `http://192.168.x.x:8123` | `https://ha.example.com` with a real certificate |
| One port per app on the firewall | One public **443** (and optional **80** redirect) |
| No SSO story | Room for forward auth (Authelia, Pocket ID, Authentik) in front of apps |
| GUI-only config | Version-controlled `Caddyfile` or Traefik static + dynamic files |

**Nginx Proxy Manager (NPM) on Unraid Community Applications is still fine** if you like click-and-done proxy hosts and HTTP-01 certificates with ports 80/443 forwarded. Move to Caddy or Traefik when you want DNS-01 (no inbound HTTP for ACME), file-based infra-as-code, or middleware patterns NPM does not expose cleanly.

![Before: many IP:port URLs; after: HTTPS subdomains routed by Caddy](/images/guides/homelab-reverse-proxy-docker/fig-02-url-before-after.svg)

## Caddy vs Traefik (honest homelab matrix)

![Comparison table: config style, learning curve, DNS-01, when to pick each proxy](/images/guides/homelab-reverse-proxy-docker/fig-06-caddy-vs-traefik.svg)

This guide implements **Caddy only**. A Traefik v3 appendix would swap the Caddy service for `traefik` plus label blocks on each backend; the same Cloudflare resolver and `proxy` network idea still apply.

## Prerequisites

1. **Domain** on Cloudflare (DNS hosted there so the API token can manage TXT records).
2. **Docker** with Compose v2 (`docker compose`, not legacy `docker-compose`).
3. **Subdomain plan**—example below uses `home.example.com`, `vault.example.com`, `status.example.com` (replace `example.com` with your zone).
4. **WAN path to Caddy** for users: forward **TCP 443** on your router to the Docker host, or terminate traffic with [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/) instead of port forwarding. DNS-01 only removes the need to open **port 80 for certificate validation**; clients still need a route to the proxy unless you use a tunnel.
5. **Cloudflare API token** with **Zone → DNS → Edit** on your homelab zone ([token template](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/)).

Create a project directory, for example `~/caddy-proxy` or `/mnt/user/appdata/caddy-proxy` on Unraid.

## TLS without opening port 80 for ACME (DNS-01)

![DNS-01 flow: Caddy, Let's Encrypt, Cloudflare API, TXT record](/images/guides/homelab-reverse-proxy-docker/fig-03-dns01-cloudflare.svg)

With **DNS-01**, Let's Encrypt proves you control the zone by reading a `_acme-challenge` TXT record. Caddy creates and deletes that record through Cloudflare's API. Your router does **not** need inbound port 80 open for renewal—useful on CGNAT or strict ISP policies. You may still publish **443** so browsers can reach Caddy (unless a tunnel handles that hop).

## Step 1 — Build Caddy with the Cloudflare DNS plugin

Official Caddy images do not include third-party DNS modules. Build once with `xcaddy`, as documented in the [caddy-dns/cloudflare](https://github.com/caddy-dns/cloudflare) repository.

Create `Dockerfile.caddy`:

```dockerfile
FROM caddy:2-builder AS builder
RUN xcaddy build \
    --with github.com/caddy-dns/cloudflare

FROM caddy:2-alpine
COPY --from=builder /usr/bin/caddy /usr/bin/caddy
```

## Step 2 — `Caddyfile`

Create `Caddyfile` in the same directory:

```caddyfile
{
	email you@example.com
	acme_dns cloudflare {env.CLOUDFLARE_API_TOKEN}
}

home.example.com {
	reverse_proxy homepage:3000
}

vault.example.com {
	reverse_proxy vaultwarden:80
}

status.example.com {
	reverse_proxy uptime-kuma:3001
}
```

Replace hostnames and email. Reload after edits: `docker compose exec caddy caddy reload --config /etc/caddy/Caddyfile`.

## Step 3 — Environment file

Create `.env` (do **not** commit to git):

```env
CLOUDFLARE_API_TOKEN=your_scoped_token_here
```

Add `.env` to `.gitignore` if you store the stack in a repository.

## Step 4 — Docker Compose (three services + Caddy)

![Compose project: Caddy publishes 443; three backends on internal proxy network](/images/guides/homelab-reverse-proxy-docker/fig-04-compose-network.svg)

Create `compose.yaml`:

```yaml
services:
  caddy:
    build:
      context: .
      dockerfile: Dockerfile.caddy
    ports:
      - "80:80"
      - "443:443"
      - "443:443/udp"
    environment:
      CLOUDFLARE_API_TOKEN: ${CLOUDFLARE_API_TOKEN}
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
      - caddy_config:/config
    networks:
      - proxy
    restart: unless-stopped

  homepage:
    image: ghcr.io/gethomepage/homepage:latest
    volumes:
      - ./homepage-config:/app/config
      - /var/run/docker.sock:/var/run/docker.sock:ro
    networks:
      - proxy
    restart: unless-stopped

  vaultwarden:
    image: vaultwarden/server:latest
    volumes:
      - vaultwarden_data:/data
    networks:
      - proxy
    restart: unless-stopped

  uptime-kuma:
    image: louislam/uptime-kuma:1
    volumes:
      - uptime_kuma_data:/app/data
    networks:
      - proxy
    restart: unless-stopped

networks:
  proxy:

volumes:
  caddy_data:
  caddy_config:
  vaultwarden_data:
  uptime_kuma_data:
```

Bring the stack up:

```bash
docker compose up -d --build
```

Check logs if certificates do not appear within a few minutes:

```bash
docker compose logs -f caddy
```

Create DNS **A** or **AAAA** records (or orange-cloud **CNAME**s) in Cloudflare pointing each subdomain at your public edge—the same target you use for WAN or tunnel ingress.

## Step 5 — Smoke test

1. From LAN, `curl -I https://home.example.com` should return `200` or `302` with a valid Let's Encrypt chain.
2. Confirm backends are **not** bound on host ports: `ss -tlnp | grep -E '3000|3001|80'` should not show the backend PIDs on `0.0.0.0` (only Caddy on 443).
3. Open Vaultwarden and Uptime Kuma in a browser; complete each app's first-time setup.

## Unraid: Community Applications (NPM / SWAG)

![Unraid CA: NPM or SWAG GUI path versus Compose Caddy stack](/images/guides/homelab-reverse-proxy-docker/fig-05-unraid-ca.svg)

On **Unraid**, install GUI proxies from **Apps** (Community Applications) when you do not want a compose repo on the array:

| Goal | CA search | Notes |
| --- | --- | --- |
| NPM-style GUI | `Nginx Proxy Manager` | Pick the well-maintained template; map `appdata`, publish **443** |
| linuxserver all-in-one | `SWAG` | Reverse proxy plus optional auth snippets; read linuxserver docs for subdomain config |
| Run this guide's stack | `Docker Compose Manager` | Optional; place files under `/mnt/user/appdata/caddy-proxy/` and run `docker compose up -d` from that path |

**CA-first rule:** if NPM or SWAG already meets your TLS and routing needs, stay there. Use this Caddy stack when you specifically want DNS-01 and a plain-text `Caddyfile` in git. During migration, **do not** bind two proxies to host port 443—stop NPM/SWAG or run Caddy on another host until cutover.

## Security baseline

![Hardening checklist: SSO, token scope, CrowdSec, no Docker socket on proxy](/images/guides/homelab-reverse-proxy-docker/fig-07-hardening.svg)

- Put **admin UIs** (Proxmox, Unraid, Portainer root) behind VPN, private DNS, or forward auth—not naked on `*.example.com`.
- **Rotate** the Cloudflare token if it leaks; never paste it into compose files committed to public GitHub.
- Consider **CrowdSec** or **Fail2ban** on auth endpoints; enable Cloudflare WAF rules on proxied orange-cloud records when using their proxy.
- This sample mounts the Docker socket only into **Homepage** for service discovery—not into Caddy. Avoid giving the reverse proxy container socket access unless you adopt a label-based proxy image and accept that risk model.

### Optional: forward auth (outline only)

Add an Authelia or Pocket ID container on `proxy`, then wrap a site block:

```caddyfile
vault.example.com {
	forward_auth authelia:9091 {
		uri /api/authz/forward-auth
		copy_headers Remote-User Remote-Groups
	}
	reverse_proxy vaultwarden:80
}
```

Exact URIs depend on your SSO image; follow that project's Caddy snippet.

## Migration from Nginx Proxy Manager

1. **Export** your NPM host list (spreadsheet or screenshots)—you need external hostname, internal IP/container, and port.
2. **Translate** each proxy host to a `Caddyfile` site block (`reverse_proxy host:port` or container name on a shared network).
3. **Run in parallel** on a lab machine or alternate port (e.g. Caddy on 8443) to validate certs via DNS-01 before touching production 443.
4. **Cut over** one service: lower TTL ahead of time, switch DNS or forwarder, stop NPM container, start Caddy on 443, verify, then migrate the next host.
5. **Rollback** by stopping Caddy and starting NPM again if a site block is wrong—keep NPM `appdata` until all hosts move.

## Common pitfalls

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Certificate stuck pending | Token lacks DNS edit on zone | Recreate Cloudflare token; confirm zone is in Cloudflare DNS |
| `502 Bad Gateway` | Backend not on `proxy` network | Add `networks: [proxy]` or fix `reverse_proxy` hostname |
| Port 443 already in use | NPM/SWAG/Traefik still running | Stop the other proxy or free the port |
| Works on LAN, fails off-LAN | Hairpin NAT or DNS | Test with mobile off Wi‑Fi; fix A record or Cloudflare proxy settings |
| Vaultwarden WebSocket errors | Missing headers | Add `header_up X-Forwarded-Proto {scheme}` if a backend requires it—see Vaultwarden reverse-proxy docs |

## Traefik sidebar (not step-by-step)

If you outgrow static site blocks, **Traefik v3** with Docker socket read-only and `certificatesResolvers.cloudflare.acme.dnsChallenge` mirrors this DNS-01 story. Swap labels on each service for Caddyfile blocks. The [Traefik Docker provider documentation](https://doc.traefik.io/traefik/providers/docker/) is the authoritative next read.

## What you should have now

- One `Caddyfile`, one `compose.yaml`, and persistent `caddy_data` for certificates.
- Three internal services reachable only through Caddy.
- DNS-01 renewals without opening WAN port 80 for Let's Encrypt.

Back up the project directory (excluding `.env` from git; store secrets in a password manager). For Unraid readers who prefer GUI installs, NPM/SWAG on Community Applications remain valid—you can adopt this compose stack when file-based config and DNS-01 matter more than clicks.