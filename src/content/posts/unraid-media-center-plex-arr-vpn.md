---
title: "Unraid Media Center: Plex, Sonarr, Radarr, Prowlarr, and qBittorrent Behind VPN"
description: "Build a complete Unraid media pipeline—automated TV and movies through a VPN-protected torrent client, organized by Sonarr and Radarr, and streamed with Plex."
pubDate: 2026-12-07
tags:
  - unraid
  - plex
  - sonarr
  - radarr
  - prowlarr
  - qbittorrent
  - vpn
category: guides
---

## Verdict

You can run a reliable, automated media center on Unraid 6.12+ by chaining **Prowlarr → Sonarr/Radarr → qBittorrent (inside Gluetun)** and pointing **Plex** at finished library folders. Torrent traffic stays on the VPN; your LAN apps talk to qBittorrent only through the Gluetun container. Expect an afternoon for first-time CA installs and path tuning; after that, adding *Dune* in Radarr on a Friday night should end with the file in Plex after download and import.

This guide uses **PUID `99` / PGID `100`** (Unraid `nobody:users`) everywhere so container writes match share permissions. Adjust if your array uses a dedicated media user—just keep one pair across every container.

Use indexers and content you are entitled to access. Public indexer names below are examples only.

![Unraid media stack data flow from Prowlarr through VPN-backed qBittorrent to Plex libraries](/images/guides/unraid-media-center/stack-diagram.svg)

## Prerequisites

1. Unraid **6.12+** with **Community Applications** installed.
2. Shares created (cache optional for `appdata`; media can live on the array):
   - `appdata` — container configs
   - `downloads` — torrent staging
   - `media` — finished libraries (or separate `movies` / `tv` shares mapped below)
3. A VPN subscription that supports **WireGuard** or **OpenVPN** (Mullvad, Proton VPN, PIA, and others work with Gluetun—check [Gluetun’s provider list](https://github.com/qdm12/gluetun-wiki/tree/main/setup/providers)).
4. Plex account (free tier is enough to claim the server).
5. Docker custom network recommended: **`mediastack`** (bridge). Create it once under **Settings → Docker → Enable custom networks**, or add `mediastack` as an extra network on each container in the templates.

Know your LAN CIDR (example: `192.168.1.0/24`). You will need it for Gluetun’s firewall exceptions.

## Architecture

| App | Role |
| --- | --- |
| **Prowlarr** | Central indexer manager; syncs indexers to Sonarr and Radarr. |
| **Sonarr** | TV automation: search, grab, rename, and move episodes into `/media/tv`. |
| **Radarr** | Movie automation into `/media/movies`. |
| **Gluetun** | VPN client with kill switch; only this container (and apps joined to its network stack) use the tunnel. |
| **qBittorrent** | Torrent download client; **network stack = Gluetun** so traffic cannot leak to your ISP. |
| **Plex** | Streams from finalized folders; no download path required. |

**Path logic:** qBittorrent writes to `downloads/incomplete` and `downloads/complete`. Sonarr/Radarr read the **complete** folder (same host paths mounted into the *arr containers), then **import** hardlink or move into `media/tv` or `media/movies`. Plex libraries point only at those media folders.

**VPN rationale:** Binding qBittorrent to Gluetun means if the VPN drops, Gluetun’s firewall blocks outbound torrent traffic instead of exposing your home IP.

## Storage layout

On the Unraid host:

| Host path | Purpose |
| --- | --- |
| `/mnt/user/appdata/gluetun` | Gluetun state |
| `/mnt/user/appdata/qbittorrent` | qBittorrent config |
| `/mnt/user/appdata/prowlarr` | Prowlarr config |
| `/mnt/user/appdata/sonarr` | Sonarr config |
| `/mnt/user/appdata/radarr` | Radarr config |
| `/mnt/user/appdata/plex` | Plex database and metadata |
| `/mnt/user/downloads/incomplete` | In-progress torrents |
| `/mnt/user/downloads/complete` | Finished torrents (visible to *arr) |
| `/mnt/user/media/tv` | Sonarr root folder |
| `/mnt/user/media/movies` | Radarr root folder |

Inside qBittorrent (container paths):

- `/downloads/incomplete`
- `/downloads/complete`

Map those to the host `downloads` paths. Sonarr/Radarr mount the same `downloads/complete` at an identical container path (e.g. `/downloads/complete`) so **remote path mapping** is often unnecessary when paths match.

## Reference: Docker Compose (v2)

Unraid installs usually come from CA templates. This compose file matches the same wiring for a standalone Docker host or for documentation. On Unraid, reproduce each service via **Apps → Add Container** with the same image, env, ports, and volumes.

```yaml
services:
  gluetun:
    image: qmcgaw/gluetun:latest
    container_name: gluetun
    cap_add:
      - NET_ADMIN
    devices:
      - /dev/net/tun:/dev/net/tun
    ports:
      - "8080:8080/tcp"   # qBittorrent Web UI (forwarded through Gluetun)
    environment:
      - VPN_SERVICE_PROVIDER=mullvad
      - VPN_TYPE=wireguard
      - WIREGUARD_PRIVATE_KEY=<YOUR_WIREGUARD_PRIVATE_KEY>
      - SERVER_COUNTRIES=USA
      - FIREWALL_OUTBOUND_SUBNETS=192.168.1.0/24
      - TZ=America/New_York
    volumes:
      - /mnt/user/appdata/gluetun:/gluetun
    restart: unless-stopped

  qbittorrent:
    image: lscr.io/linuxserver/qbittorrent:latest
    container_name: qbittorrent
    network_mode: "service:gluetun"
    depends_on:
      - gluetun
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
      - WEBUI_PORT=8080
    volumes:
      - /mnt/user/appdata/qbittorrent:/config
      - /mnt/user/downloads:/downloads
    restart: unless-stopped

  prowlarr:
    image: lscr.io/linuxserver/prowlarr:latest
    container_name: prowlarr
    ports:
      - "9696:9696"
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
    volumes:
      - /mnt/user/appdata/prowlarr:/config
    restart: unless-stopped

  sonarr:
    image: lscr.io/linuxserver/sonarr:latest
    container_name: sonarr
    ports:
      - "8989:8989"
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
    volumes:
      - /mnt/user/appdata/sonarr:/config
      - /mnt/user/media/tv:/tv
      - /mnt/user/downloads:/downloads
    restart: unless-stopped

  radarr:
    image: lscr.io/linuxserver/radarr:latest
    container_name: radarr
    ports:
      - "7878:7878"
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
    volumes:
      - /mnt/user/appdata/radarr:/config
      - /mnt/user/media/movies:/movies
      - /mnt/user/downloads:/downloads
    restart: unless-stopped

  plex:
    image: lscr.io/linuxserver/plex:latest
    container_name: plex
    network_mode: host
    environment:
      - PUID=99
      - PGID=100
      - TZ=America/New_York
      - VERSION=docker
      - PLEX_CLAIM=<YOUR_PLEX_CLAIM_TOKEN>
    volumes:
      - /mnt/user/appdata/plex:/config
      - /mnt/user/media/tv:/tv
      - /mnt/user/media/movies:/movies
    restart: unless-stopped
```

On Unraid, set qBittorrent’s template **Network Type** to **Container: gluetun** instead of `network_mode: service:gluetun`. Plex on Unraid is often **host** network for discovery and hardware transcoding.

## Step 1 — Install Gluetun and qBittorrent (VPN)

![Community Applications search for Gluetun and related containers](/images/guides/unraid-media-center/fig-02-unraid-apps.svg)

1. Open **Apps** in the Unraid web UI, search **Gluetun**, and install **binhex** or official **qmcgaw/gluetun** template.
2. Configure VPN variables for your provider. Example (WireGuard / Mullvad):

![Gluetun environment variables for VPN provider, LAN subnet, and Web UI port](/images/guides/unraid-media-center/fig-03-gluetun-env.svg)

| Variable | Example | Notes |
| --- | --- | --- |
| `VPN_SERVICE_PROVIDER` | `mullvad` | Must match Gluetun wiki name. |
| `VPN_TYPE` | `wireguard` | Or `openvpn` per provider. |
| `WIREGUARD_PRIVATE_KEY` | `<YOUR_WIREGUARD_PRIVATE_KEY>` | From VPN dashboard. |
| `SERVER_COUNTRIES` | `USA` | Optional filter. |
| `FIREWALL_OUTBOUND_SUBNETS` | `192.168.1.0/24` | Your LAN—allows Sonarr/Radarr/your PC to reach port 8080. |

3. Add port **8080 → 8080** on the Gluetun container (Web UI entry point).
4. Install **linuxserver/qbittorrent** (or **binhex-qbittorrentvpn** only if you prefer an all-in-one image; this guide uses Gluetun + ls.io qBittorrent).
5. Set qBittorrent **Network Type** to **gluetun** (container network). Do not publish separate host ports on qBittorrent—the UI is reached via Gluetun’s 8080.
6. Map volumes on qBittorrent:

| Host | Container |
| --- | --- |
| `/mnt/user/appdata/qbittorrent` | `/config` |
| `/mnt/user/downloads` | `/downloads` |

7. Start Gluetun first, then qBittorrent. Open `http://<unraid-ip>:8080`.

![qBittorrent Web UI reachable on port 8080 through the VPN container](/images/guides/unraid-media-center/fig-04-qbittorrent-webui.svg)

8. In qBittorrent **Settings → Downloads**, set default save path `/downloads/complete` and incomplete folder `/downloads/incomplete`.
9. Confirm VPN: check Gluetun logs for `healthy` or compare your public IP from a machine on LAN vs. what Gluetun reports— they should differ when the tunnel is up.

**Alternative:** `binhex-qbittorrentvpn` bundles VPN + client in one template. The same path and permission rules apply; only one container name is used for the download client host in Sonarr/Radarr.

## Step 2 — Prowlarr

1. Install **linuxserver/prowlarr** from CA. Port **9696**. Map `/mnt/user/appdata/prowlarr` → `/config`.
2. Open `http://<unraid-ip>:9696`, create credentials.
3. **Indexers → Add indexer** — start with one public example (e.g. a generic public torrent indexer supported by Prowlarr). For private trackers, use credentials you already have.
4. Some sites need **FlareSolverr**; if an indexer test fails with Cloudflare errors, add FlareSolverr from CA and point Prowlarr at it—only when needed.
5. **Settings → Apps → Add application → Sonarr** and **Radarr**. Use each app’s URL (`http://sonarr:8989` or LAN IP if not on shared network) and API key from Sonarr/Radarr **Settings → General**.

![Prowlarr indexers and full sync to Sonarr and Radarr](/images/guides/unraid-media-center/fig-05-prowlarr-sync.svg)

6. Enable **Sync App Indexers** (Full sync) so Sonarr and Radarr receive indexer definitions from Prowlarr.

## Step 3 — Sonarr and Radarr

### Sonarr (TV)

1. Install from CA; port **8989**. Volumes: `appdata/sonarr` → `/config`, `media/tv` → `/tv`, `downloads` → `/downloads`.
2. **Settings → Media Management → Root Folders** — add `/tv` (container path).

![Sonarr download client aimed at host gluetun on port 8080](/images/guides/unraid-media-center/fig-06-sonarr-download-client.svg)

3. **Settings → Download Clients → Add → qBittorrent**:
   - Host: `gluetun` (or your Gluetun container name; use LAN IP if hostnames fail)
   - Port: `8080`
   - Username/password: qBittorrent Web UI credentials
   - Category: `tv-sonarr` (create automatically on first grab)
4. **Settings → Profiles** — **HD-1080p** or **Any** is a sane default for v1.
5. **Settings → General → Security** — copy **API key** for Prowlarr.

### Radarr (movies)

1. Install from CA; port **7878**. Map `media/movies` → `/movies` and same `downloads` mount.
2. Root folder `/movies`:

![Radarr and Sonarr root folder paths mapped to Unraid media shares](/images/guides/unraid-media-center/fig-07-radarr-root-folder.svg)

3. Download client identical to Sonarr; use category `movies-radarr`.
4. Copy API key into Prowlarr if not done yet.

### Remote path mapping

If Sonarr/Radarr complain they cannot find completed downloads, add **Settings → Download Clients → Remote Path Mappings** only when container paths differ—for example, qBittorrent sees `/downloads/complete` but Sonarr sees a different mount. Matching mounts as in this guide usually avoids extra mappings.

## Step 4 — Plex

1. Install **linuxserver/plex** (often **host** network). Set `PLEX_CLAIM` from [plex.tv/claim](https://www.plex.tv/claim/) (token expires quickly—claim soon after start).
2. Map `media/tv` and `media/movies` read-only if you prefer; read-write is fine with Plex.
3. **Libraries → Add → Movies** → folder `/movies` (container). **TV Shows** → `/tv`.

![Plex library folders for movies and TV on Unraid media shares](/images/guides/unraid-media-center/fig-08-plex-library.svg)

4. **Settings → Server → Library** — disable “empty trash” auto-delete during testing.
5. **Hardware transcoding:** If your Unraid box has an Intel CPU with iGPU, enable **Settings → Transcoder → Use hardware acceleration** and pass `/dev/dri` into the container in the Plex template. AMD and NVIDIA need different device nodes—**[NEEDS VERIFICATION]** for your exact CPU/GPU.

## Smoke test

1. In Sonarr, **Add New Series** → pick a show with a small season → **Monitor: First Season** → **Add**.
2. **Manual Search** on one episode → download a release. Watch qBittorrent on port 8080—the torrent should appear with category `tv-sonarr`.
3. When finished, Sonarr should **import** into `/tv` and mark the episode green.
4. In Radarr, **Add New Movie** (e.g. *Dune*), search, download one release; confirm import to `/movies`.
5. In Plex, **Scan library files** on Movies and TV. Play the items on a client.

That is the Friday-night flow: Radarr grab → VPN torrent → import → Plex scan.

## Troubleshooting

- **Permission denied on import** — Confirm all containers use **PUID 99 / PGID 100** and shares are not `readonly` for `downloads` and `media`. Run `chown -R nobody:users` on host paths only if you understand the impact.
- **VPN leak or no connectivity** — Gluetun must be healthy before qBittorrent starts. Recheck `FIREWALL_OUTBOUND_SUBNETS` and provider credentials; torrents should stall if VPN is down (by design).
- **Sonarr cannot connect to qBittorrent** — Host must be the **Gluetun container name**, port **8080**, not qBittorrent’s IP. From Sonarr, use test connection.
- **Wrong download path / imports stuck at 0%** — Align qBittorrent save paths with the `downloads` volume; enable **Use hardlinks** in Sonarr/Radarr only when torrent and library live on the same filesystem.
- **Indexer SSL or API errors** — Re-test in Prowlarr; update indexer URL; add FlareSolverr only for Cloudflare-protected indexers.
- **Plex empty after import** — Library paths must match where Radarr/Sonarr moved files; check naming (Radarr/Sonarr rename formats should be default for v1).

## What you built

A single Unraid stack where indexers flow through Prowlarr, TV and movies automate through Sonarr and Radarr, torrents stay inside Gluetun-backed qBittorrent, and Plex serves the finished libraries—without pointing Plex at your download folder.

Kira can replace placeholder figures with live Unraid screenshots when available; diagram and paths remain valid.